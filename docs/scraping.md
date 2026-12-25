# Penjelasan Proses Web Scraping & Data Cleaning (`src/scrape_clean.py`)

Dokumen ini menjadi panduan terukur untuk menjelaskan **cara kerja pengambilan data (*web scraping*)**, **pembersihan data (*data cleaning*)**, dan **cara mendemokan skrip** saat presentasi UAS Statistik.

---

## 1. Alur Pipeline

```mermaid
flowchart LR
    A["FRED (Halaman HTML & CSV)\nDFF & DGS10"] -->|"requests + BeautifulSoup"| C["data/raw/\n4 file *_raw.csv"]
    B["Yahoo Finance (Chart JSON)\nDX-Y.NYB & USDIDR=X"] -->|"requests + JSON manual"| C
    C -->|"load_clean()\nMerge & ffill"| D["Penyatuan Kalender\nHari Kerja (2021–2026)"]
    D -->|"clean_bad_ticks()\nwindow=31, thr=1.7%"| E["data/processed/\ndataset_final_clean.csv\n(1.550 baris, 0 NaN)"]
```

---

## 2. Sumber Data & Parameter Scraping (Terukur)

Rentang waktu penarikan: **`2021-01-01` s.d. `2026-12-18`** (didefinisikan pada `START` dan `END` di baris 12–13; `YAHOO_END = "2026-12-19"` di baris 14).

| Variabel | Kode / Ticker | Sumber Resmi | Metode Scraping Python | Output Mentah (`data/raw/`) | Baris Mentah | Rentang Aktual |
| :--- | :--- | :--- | :--- | :--- | :---: | :--- |
| **`Fed_Rate`** | `DFF` | FRED (`fred.stlouisfed.org/series/DFF`) | `requests` + `BeautifulSoup` (HTML) + CSV | `fed_rate_raw.csv` | 2.178 | 2021-01-01 – 2026-12-18 |
| **`US10Y`** | `DGS10` | FRED (`fred.stlouisfed.org/series/DGS10`) | `requests` + `BeautifulSoup` (HTML) + CSV | `us10y_raw.csv` | 1.555 | 2021-01-04 – 2026-12-18 |
| **`DXY`** | `DX-Y.NYB` | Yahoo Finance (`query1.finance.yahoo.com/v8/finance/chart/DX-Y.NYB`) | `requests` + parsing JSON manual | `dxy_raw.csv` | 1.500 | 2021-01-04 – 2026-12-18 |
| **`USD_IDR`** | `USDIDR=X` | Yahoo Finance (`query1.finance.yahoo.com/v8/finance/chart/USDIDR=X`) | `requests` + parsing JSON manual | `usdidr_raw.csv` | 1.551 | 2021-01-01 – 2026-12-18 |

> **Catatan teknis `YAHOO_END = "2026-12-19"` pada Yahoo Finance:** parameter Unix timestamp `period2` di *endpoint* grafik Yahoo Finance bersifat *exclusive*, sehingga ditulis `+1 hari` agar data penutupan tanggal `2026-12-18` tetap ikut terambil.

---

## 3. Bedah Kode `src/scrape_clean.py` per Fungsi

| Fungsi | Baris | Tugas | Detail Teknis |
| :--- | :---: | :--- | :--- |
| `scrape_fred_metadata(series_id)` | 24–49 | Scrape metadata HTML resmi seri FRED | Mengirim HTTP `GET` ke `https://fred.stlouisfed.org/series/{series_id}` lalu mem-parsing HTML menggunakan `BeautifulSoup` untuk mengekstrak judul resmi (`h1#series-title-text-container`) dan stempel pembaruan (`span.updated-text`), lalu mencetaknya di log terminal. |
| `scrape_fred(series_id, out_file)` | 52–62 | Ambil metadata + data historis `DFF` & `DGS10` | Memanggil `scrape_fred_metadata()`, lalu mengirim HTTP `GET` ke `fredgraph.csv` dengan `HEADERS = {"User-Agent": "Mozilla/5.0"}` dan `timeout=30`, cek error via `raise_for_status()`, baca teks CSV lewat `io.StringIO` ke `pandas`, dan simpan ke `data/raw/`. |
| `scrape_yahoo(ticker, out_file)` | 65–89 | Scrape data historis `DX-Y.NYB` & `USDIDR=X` secara manual (JSON) | Mengonversi `START` & `YAHOO_END` ke Unix timestamp (`period1`, `period2`), menembak langsung `https://query1.finance.yahoo.com/v8/finance/chart/{ticker}` (`interval=1d`) via `requests.get()`, lalu parsing JSON manual di Python: ekstrak array `timestamp` (dikonversi ke `YYYY-MM-DD` sesuai `exchangeTimezoneName` bursa) dan `indicators.quote[0].close`, buang nilai `None`, lalu simpan ke `data/raw/`. |
| `run_scraping()` | 92–96 | Orkestrator scraping | Menjalankan 2x `scrape_fred()` dan 2x `scrape_yahoo()` secara berurutan. |
| `load_clean(...)` | 99–110 | Standarisasi tiap file mentah | Menyamakan nama kolom tanggal ke `Date`, membersihkan karakter `%` dan `,`, konversi ke tipe `datetime` dan numerik (`errors="coerce"`), lalu hapus tanggal kosong & duplikat. |
| `clean_bad_ticks(series, window=31, threshold=0.017)` | 113–141 | Deteksi & koreksi *glitch* kuotasi `USD_IDR` | Menandai titik sebagai `NaN` jika **keduanya** terpenuhi: lonjakan dari harga valid sebelumnya `> 1,7%` **dan** deviasi dari median lokal 31 hari `> 1,7%`. Nilai `NaN` diisi dengan **interpolasi linear**. |
| `run_cleaning()` | 144–162 | Penggabungan & penyimpanan final | `left-merge` dengan basis kalender `USD_IDR`, urutkan tanggal, `ffill()` hari libur yang tidak sinkron, `dropna()`, potong ke rentang `START:END`, bersihkan *bad-tick*, simpan ke `data/processed/dataset_final_clean.csv`. |

### Blok `__main__` (baris 165–170)
- Jika dijalankan dengan flag **`--clean-only`** dan keempat file mentah sudah ada di `data/raw/`, skrip **langsung melompat ke `run_cleaning()`** tanpa akses internet.
- Tanpa `--clean-only` (atau jika salah satu file mentah belum ada), skrip menjalankan `run_scraping()` lalu `run_cleaning()`.

---

## 4. Bukti Terukur *Data Cleaning* (*Before vs After*)

| Metrik | Sebelum Cleaning (`data/raw/`) | Sesudah Cleaning (`data/processed/dataset_final_clean.csv`) |
| :--- | :--- | :--- |
| **Jumlah baris per variabel** | Tidak seragam (`2.178`, `1.555`, `1.500`, `1.551`) | **Seragam: `1.550` baris** (`2021-01-04` – `2026-12-18`) |
| **Kalender** | Campuran (7 hari/minggu, hari libur AS, hari bursa) | **1 kalender hari kerja valas** (berbasis `USD_IDR`) |
| **Missing values (`NaN`)** | Ada pada hari libur pasar obligasi AS & perbedaan libur | **`0`** di seluruh 4 kolom |
| **Baris `2021-01-01`** | Ada di `fed_rate_raw.csv` & `usdidr_raw.csv` | Terpotong oleh `dropna()` karena `DXY` & `US10Y` baru mulai `2021-01-04` |
| **Anomali / *bad-tick* `USD_IDR`** | Ada kuotasi *glitch* sesaat di Yahoo Finance | **18 titik dikoreksi** (ambang `> 1,7%`, window median 31 hari, interpolasi linear) |

---

## 5. Cara Menjalankan & Demo Saat Presentasi

Pastikan berada di root proyek dalam environment aktif (WSL):
```bash
cd ~/perkuliahan/statistik_usd
source venv/bin/activate
```

### Opsi A — Demo Aman (Live Check Tanpa Menimpa File) *(Paling Direkomendasikan)*
Menunjukkan koneksi langsung ke server FRED & Yahoo Finance sekaligus menampilkan status HTTP `200` dan cuplikan data terbaru tanpa mengubah `data/`:
```bash
python -c "
import requests, io, pandas as pd
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
from bs4 import BeautifulSoup

headers = {'User-Agent': 'Mozilla/5.0'}
html = requests.get('https://fred.stlouisfed.org/series/DFF', headers=headers, timeout=30)
soup = BeautifulSoup(html.text, 'html.parser')
print('FRED HTML Status:', html.status_code, '| Judul:', soup.find('h1').get_text(' ', strip=True))
r_csv = requests.get('https://fred.stlouisfed.org/graph/fredgraph.csv?id=DFF&cosd=2021-01-01&coed=2026-12-18', headers=headers, timeout=30)
print(pd.read_csv(io.StringIO(r_csv.text)).tail(3))

p1 = int(datetime(2026, 12, 1, tzinfo=timezone.utc).timestamp())
p2 = int(datetime(2026, 12, 19, tzinfo=timezone.utc).timestamp())
r_yf = requests.get('https://query1.finance.yahoo.com/v8/finance/chart/USDIDR=X', params={'period1': p1, 'period2': p2, 'interval': '1d'}, headers=headers, timeout=30)
res = r_yf.json()['chart']['result'][0]
tz = ZoneInfo(res['meta'].get('exchangeTimezoneName', 'UTC'))
rows = [{'Date': datetime.fromtimestamp(t, tz=tz).strftime('%Y-%m-%d'), 'Close': c} for t, c in zip(res['timestamp'], res['indicators']['quote'][0]['close']) if c is not None]
print('\nYahoo Chart JSON Status:', r_yf.status_code)
print(pd.DataFrame(rows).tail(3))
"
```

### Opsi B — Jalankan Ulang Cleaning Saja (Offline, Aman)
```bash
python src/scrape_clean.py --clean-only
```
Output yang muncul: `[INFO] Pembersihan outlier/glitch USD_IDR: 18 hari anomali dikoreksi.`, ringkasan jumlah baris (`1550`), statistik deskriptif, dan pengecekan `isna().sum()` = `0`.

### Opsi C — Jalankan Full Scraping + Cleaning (Online)
```bash
python src/scrape_clean.py
```
> **Peringatan:** Opsi C menimpa isi `data/raw/` dan `data/processed/dataset_final_clean.csv`. Karena Yahoo Finance terkadang merevisi data historis, lakukan `git commit` sebelum demo dan kembalikan bila diperlukan dengan:
> ```bash
> git checkout -- data/
> ```

---

## 6. Jawaban Terukur untuk Pertanyaan Dosen (Q&A)

* **Tanya: *"Bagaimana cara kerja web scraping kalian di Python — pakai library apa saja?"***
  * **Jawab:** *"Kami melakukan web scraping manual tanpa library wrapper instan, melainkan menggabungkan `requests` dan `BeautifulSoup` serta parsing JSON/CSV langsung di Python. Untuk data FRED (`DFF`, `DGS10`), `BeautifulSoup` mem-parsing halaman HTML resminya untuk mengekstrak judul seri dan informasi update sebelum `requests` menarik tabel historis CSV-nya. Untuk data Yahoo Finance (`DX-Y.NYB`, `USDIDR=X`), `requests` menembak langsung endpoint JSON grafik (`v8/finance/chart`) lalu kami parsing manual array `timestamp` dan `close`-nya dengan penyesuaian zona waktu bursa. Seluruh file mentah hasil tarikan tersimpan utuh di `data/raw/`."*
* **Tanya: *"Apa gunanya `HEADERS = {'User-Agent': 'Mozilla/5.0'}`?"***
  * **Jawab:** *"Agar permintaan HTTP dari Python dikenali seperti permintaan dari browser standar dan tidak ditolak oleh server sumber."*
* **Tanya: *"Kenapa angka `1,7%` dan `window=31` untuk membersihkan `USD_IDR`?"***
  * **Jawab:** *"Di pasar valas USD/IDR normalnya pergerakan harian jarang melonjak di atas 1,7% lalu langsung kembali ke harga semula keesokan harinya. Dengan syarat ganda—lonjakan >1,7% dari harga valid terakhir **sekaligus** menyimpang >1,7% dari median lokal 31 hari—kami hanya menangkap glitch kuotasi Yahoo Finance (18 titik) tanpa menghapus tren depresiasi yang asli."*
* **Tanya: *"Kenapa baris data menyusut dari 2.178 (`fed_rate_raw.csv`) menjadi 1.550?"***
  * **Jawab:** *"Karena `DFF` FRED mencatat data 7 hari penuh termasuk Sabtu–Minggu. Saat digabungkan dengan kalender hari kerja valas (`USD_IDR`), akhir pekan otomatis tersaring, lalu tanggal `2021-01-01` yang belum memiliki data `DXY` dan `US10Y` dihapus agar seluruh variabel sejajar di 1.550 hari kerja (4 Jan 2021 – 18 Des 2026) tanpa nilai kosong."*
