# Penjelasan Proses Web Scraping & Data Cleaning (`src/scrape_clean.py`)

Dokumen ini menjadi panduan terukur untuk menjelaskan **cara kerja pengambilan data (*web scraping*)**, **pembersihan data (*data cleaning*)**, dan **cara mendemokan skrip** saat presentasi UAS Statistik.

---

## 1. Alur Pipeline

```mermaid
flowchart LR
    A["FRED (CSV Endpoint)\nDFF & DGS10"] -->|"requests.get()"| C["data/raw/\n4 file *_raw.csv"]
    B["Yahoo Finance\nDX-Y.NYB & USDIDR=X"] -->|"yf.download()"| C
    C -->|"load_clean()\nMerge & ffill"| D["Penyatuan Kalender\nHari Kerja (2021–2026)"]
    D -->|"clean_bad_ticks()\nwindow=31, thr=1.7%"| E["data/processed/\ndataset_final_clean.csv\n(1.550 baris, 0 NaN)"]
```

---

## 2. Sumber Data & Parameter Scraping (Terukur)

Rentang waktu penarikan: **`2021-01-01` s.d. `2026-12-18`** (didefinisikan pada `START` dan `END` di baris 9–10).

| Variabel | Kode / Ticker | Sumber Resmi | Library Python | Output Mentah (`data/raw/`) | Baris Mentah | Rentang Aktual |
| :--- | :--- | :--- | :--- | :--- | :---: | :--- |
| **`Fed_Rate`** | `DFF` | FRED (St. Louis Fed) | `requests` | `fed_rate_raw.csv` | 2.178 | 2021-01-01 – 2026-12-18 |
| **`US10Y`** | `DGS10` | FRED (St. Louis Fed) | `requests` | `us10y_raw.csv` | 1.555 | 2021-01-04 – 2026-12-18 |
| **`DXY`** | `DX-Y.NYB` | Yahoo Finance | `yfinance` | `dxy_raw.csv` | 1.500 | 2021-01-04 – 2026-12-18 |
| **`USD_IDR`** | `USDIDR=X` | Yahoo Finance | `yfinance` | `usdidr_raw.csv` | 1.551 | 2021-01-01 – 2026-12-18 |

> **Catatan teknis `end="2026-12-19"` pada Yahoo Finance:** parameter `end` di `yfinance` bersifat *exclusive*, sehingga ditulis `+1 hari` agar data tanggal `2026-12-18` tetap ikut terambil.

---

## 3. Bedah Kode `src/scrape_clean.py` per Fungsi

| Fungsi | Baris | Tugas | Detail Teknis |
| :--- | :---: | :--- | :--- |
| `scrape_fred(series_id, out_file)` | 20–29 | Ambil data `DFF` & `DGS10` dari server FRED | Mengirim HTTP `GET` ke `fredgraph.csv` dengan `HEADERS = {"User-Agent": "Mozilla/5.0"}` dan `timeout=30`, cek error via `raise_for_status()`, lalu baca teks CSV dengan `io.StringIO` ke `pandas` dan simpan ke `data/raw/`. |
| `scrape_yahoo(ticker, out_file)` | 32–40 | Ambil data `DX-Y.NYB` & `USDIDR=X` dari Yahoo Finance | Memanggil `yf.download(..., auto_adjust=False, progress=False)`, meratakan kolom jika berbentuk `MultiIndex`, lalu menyimpan kolom `Close` ke `data/raw/`. |
| `run_scraping()` | 43–47 | Orkestrator scraping | Menjalankan 2x `scrape_fred()` dan 2x `scrape_yahoo()` secara berurutan. |
| `load_clean(...)` | 50–61 | Standarisasi tiap file mentah | Menyamakan nama kolom tanggal ke `Date`, membersihkan karakter `%` dan `,`, konversi ke tipe `datetime` dan numerik (`errors="coerce"`), lalu hapus tanggal kosong & duplikat. |
| `clean_bad_ticks(series, window=31, threshold=0.017)` | 64–92 | Deteksi & koreksi *glitch* kuotasi `USD_IDR` | Menandai titik sebagai `NaN` jika **keduanya** terpenuhi: lonjakan dari harga valid sebelumnya `> 1,7%` **dan** deviasi dari median lokal 31 hari `> 1,7%`. Nilai `NaN` diisi dengan **interpolasi linear**. |
| `run_cleaning()` | 95–113 | Penggabungan & penyimpanan final | `left-merge` dengan basis kalender `USD_IDR`, urutkan tanggal, `ffill()` hari libur yang tidak sinkron, `dropna()`, potong ke rentang `START:END`, bersihkan *bad-tick*, simpan ke `data/processed/dataset_final_clean.csv`. |

### Blok `__main__` (baris 116–121)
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
import requests, io, pandas as pd, yfinance as yf
r = requests.get('https://fred.stlouisfed.org/graph/fredgraph.csv?id=DFF&cosd=2021-01-01&coed=2026-12-18', headers={'User-Agent':'Mozilla/5.0'}, timeout=30)
print('FRED HTTP Status:', r.status_code)
print(pd.read_csv(io.StringIO(r.text)).tail(3))
print('\nYahoo USDIDR=X:')
print(yf.download('USDIDR=X', start='2026-12-01', progress=False)[['Close']].tail(3))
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

* **Tanya: *"Kenapa pakai `requests` + `yfinance`, bukan `BeautifulSoup`?"***
  * **Jawab:** *"Karena FRED menyediakan endpoint CSV langsung dan Yahoo Finance memiliki pustaka Python resmi berbasis komunitas (`yfinance`). Secara fungsional Python tetap mengirim HTTP request otomatis ke server web sumber tanpa unduh manual, lebih stabil terhadap perubahan tampilan HTML, dan bebas error parsing. Seluruh file mentah hasil tarikan tersimpan utuh di `data/raw/`."*
* **Tanya: *"Apa gunanya `HEADERS = {'User-Agent': 'Mozilla/5.0'}`?"***
  * **Jawab:** *"Agar permintaan HTTP dari Python dikenali seperti permintaan dari browser standar dan tidak ditolak oleh server sumber."*
* **Tanya: *"Kenapa angka `1,7%` dan `window=31` untuk membersihkan `USD_IDR`?"***
  * **Jawab:** *"Di pasar valas USD/IDR normalnya pergerakan harian jarang melonjak di atas 1,7% lalu langsung kembali ke harga semula keesokan harinya. Dengan syarat ganda—lonjakan >1,7% dari harga valid terakhir **sekaligus** menyimpang >1,7% dari median lokal 31 hari—kami hanya menangkap glitch kuotasi Yahoo Finance (18 titik) tanpa menghapus tren depresiasi yang asli."*
* **Tanya: *"Kenapa baris data menyusut dari 2.178 (`fed_rate_raw.csv`) menjadi 1.550?"***
  * **Jawab:** *"Karena `DFF` FRED mencatat data 7 hari penuh termasuk Sabtu–Minggu. Saat digabungkan dengan kalender hari kerja valas (`USD_IDR`), akhir pekan otomatis tersaring, lalu tanggal `2021-01-01` yang belum memiliki data `DXY` dan `US10Y` dihapus agar seluruh variabel sejajar di 1.550 hari kerja (4 Jan 2021 – 18 Des 2026) tanpa nilai kosong."*
