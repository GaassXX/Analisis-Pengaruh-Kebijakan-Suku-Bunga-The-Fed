# Analisis Pengaruh Kebijakan Suku Bunga The Fed, Indeks Dolar AS (DXY), dan Yield Obligasi AS 10 Tahun terhadap Nilai Tukar USD/IDR Periode 2021–2026 Menggunakan Regresi Linear Berganda dan XGBoost

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/GaassXX/Analisis-Pengaruh-Kebijakan-Suku-Bunga-The-Fed/blob/main/analisis_usd_idr_colab.ipynb)

### Mata Kuliah: Statistik — Kelompok 8
| NIM | Nama Anggota |
| :--- | :--- |
| `20240801119` | **Fadhil Afiq Badruzzaman** |
| `20240801187` | **Rizqi Bagas Wicaksono** |
| `20240801047` | **Zefhana Ananda** |

---

Repositori proyek **UAS Statistik** yang menganalisis pengaruh indikator moneter dan pasar keuangan Amerika Serikat terhadap nilai tukar Rupiah (`USD/IDR`) periode **2021–2026** menggunakan **Regresi Linear Berganda (OLS)** dan **XGBoost Regressor**.

---

## Latar Belakang Profesi, Lingkup & Kriteria Data
* **Bidang Profesi Terkait:** *Financial Data Analyst*, *Quantitative Researcher*, serta *Treasury & FX Risk Analyst* (di sektor perbankan, *fintech*, perusahaan ekspor-impor, dan manajemen risiko korporasi).
* **Alasan Ketertarikan Kelompok:** Pergerakan kurs `USD/IDR` berdampak langsung pada biaya impor bahan baku, pengadaan infrastruktur teknologi (*cloud server* & perangkat keras), hingga stabilitas harga domestik. Kelompok kami tertarik mempraktikkan bagaimana seorang *Data Analyst* di bidang keuangan memadukan **Statistik Inferensial (OLS)** untuk mengukur besaran dampak kebijakan moneter AS secara ilmiah dan **Machine Learning (XGBoost)** untuk menguji batas akurasi prediksi nilai tukar dibanding tolok ukur pasar (*random walk*).
* **Lingkup & Kriteria Data:**
  * **Cakupan Waktu:** Data sekunder deret waktu (*time-series*) harian selama 6 tahun (**4 Januari 2021 – 18 Desember 2026**, total **$N = 1.550$ hari kerja**), mencakup siklus bunga rendah pasca-pandemi (2021), kenaikan agresif bunga The Fed (2022–2023), fase suku bunga puncak (2024), hingga penyesuaian suku bunga & gejolak *yield* obligasi AS (2025–2026).
  * **Kriteria Kualitas & Pembersihan Data:** Diambil langsung dari sumber institusi resmi **FRED (Federal Reserve Bank of St. Louis)** dan **Yahoo Finance**, diselaraskan hari kerjanya (*forward-fill* pada hari libur salah satu negara), dibersihkan dari **18 titik *bad-tick/glitch* kuotasi harian** (>1,7% lonjakan sesaat menyimpang dari median lokal 31 hari), serta disesuaikan perbedaan zona waktu penutupan pasar AS ($t-1$) terhadap pembukaan pasar Rupiah ($t$).

---

## Jalankan Langsung di Google Colab
Klik tombol **Open in Colab** di atas, lalu pilih menu **`Runtime` -> `Run all`**. Notebook sudah bersifat mandiri (*self-contained*): otomatis menginstal *library*, memuat dataset bersih (atau menarik ulang dari FRED & Yahoo Finance bila diperlukan), serta menampilkan seluruh tabel uji statistik dan grafik visualisasi.

---

## Variabel Penelitian
| Peran | Nama Kolom | Deskripsi | Sumber Data |
| :--- | :--- | :--- | :--- |
| **Target ($Y$)** | `USD_IDR` | Nilai Tukar Rupiah per 1 Dolar AS (Rp) | Yahoo Finance (`USDIDR=X`) |
| **Fitur ($X_1$)** | `Fed_Rate` | Suku Bunga Acuan The Fed / *Effective Federal Funds Rate* (%) | FRED (`DFF`) |
| **Fitur ($X_2$)** | `DXY` | Indeks Dolar AS (*US Dollar Index*) | Yahoo Finance (`DX-Y.NYB`) |
| **Fitur ($X_3$)** | `US10Y` | *Yield* Obligasi Pemerintah AS Tenor 10 Tahun (%) *(10 tahun = tenor surat utang acuan global yang diperdagangkan & berubah nilainya setiap hari)* | FRED (`DGS10`) |

---

## Ringkasan Temuan Utama
1. **Uji Pengaruh — Dasar Kesimpulan Utama pada Model 2 (OLS *First Difference* + HAC, Zona Waktu AS $t-1 \to$ RI $t$):**
   * Karena pada data *Level* seluruh variabel tidak stasioner (ADF $p > 0.22$) sehingga rentan terkena regresi lancung (*spurious regression*), **kesimpulan uji hipotesis penelitian didasarkan penuh pada Model 2 (*First Difference*)** yang sudah stasioner (ADF $p = 0.0000$), bebas multikolinearitas (**VIF** `1.00`–`1.15` < 10), dan lolos uji homoskedastisitas **Breusch-Pagan** ($p = 0.1656 > 0.05$). Autokorelasi sisa pada model perubahan harian (Breusch-Godfrey $p < 0.05$) ditangani menggunakan *standard error* robust **Newey-West (HAC)**.
   * Secara simultan (**Uji F**, $p < 0.001$; $R^2$ perubahan harian = `13,80%`), ketiga variabel berpengaruh signifikan terhadap perubahan kurs Rupiah. Secara parsial (**Uji t/z Robust HAC**), penguatan **`DXY` (+Rp56,70/poin, $p < 0.001$)** dan kenaikan **`US10Y` (+Rp71,91/%, $p = 0.0249$)** signifikan melemahkan Rupiah, sedangkan perubahan harian `Fed_Rate` (+Rp30,10/%, $p = 0.5386$) tidak signifikan secara langsung karena ekspektasi suku bunga sudah lebih dulu diserap pasar melalui `US10Y` dan `DXY`.
2. **Komparasi Akurasi Prediksi dengan Pembanding *Baseline Kurs Kemarin* (Train 80% vs Test 20%):**
   * Pada model statis tanpa *differencing/lag*, XGBoost gagal melakukan ekstrapolasi ketika kurs menembus rekor baru di tahun 2026 ($R^2 < 0$).
   * Pada kerangka **Time-Series ($\Delta + \text{Lag}$)**, kami menyertakan **`Baseline Naif (Kurs Kemarin)`** ($\hat{Y}_t = Y_{t-1}$) sebagai pembanding jujur: sebagian besar angka $R^2 \approx 0,986$ pada level Rupiah berasal dari posisi kurs hari sebelumnya. Namun dilihat dari penurunan RMSE/MAE dan kemampuan menjelaskan perubahan harian (**$R^2_\Delta$**), **OLS Dinamis** dan terutama **XGBoost Dinamis** terbukti mampu melampaui tebakan naif *kurs kemarin*:

| Model & Pendekatan | RMSE (Rp) | MAE (Rp) | MAPE (%) | $R^2$ (Level) | $R^2_\Delta$ (Perubahan Harian) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| OLS *(Statis - Level)* | 1.105,00 | 1.024,17 | 5,82% | -2,4023 | - |
| XGBoost *(Statis - Level)* | 1.673,24 | 1.524,57 | 8,64% | -6,8011 | - |
| *Baseline Naif (Kurs Kemarin)* | *71,41* | *47,45* | *0,27%* | *0,9858* | *-0,0070* |
| **OLS *(Time-Series $\Delta$ + Lag)*** | **67,53** | **45,05** | **0,26%** | **0,9873** | **0,0996 (10,0%)** |
| **XGBoost *(Time-Series $\Delta$ + Lag)*** | **66,62** | **44,05** | **0,25%** | **0,9876** | **0,1238 (12,4%)** |

---

## Struktur Repositori
```text
├── analisis_usd_idr_colab.ipynb          # Notebook interaktif siap jalan di Google Colab
├── slide_presentasi.md                   # Skrip bicara 10 slide (dibagi 3 anggota), bedah grafik, kamus angka & Q&A
├── panduan.md                            # Referensi detail hasil analisis & metodologi UAS
├── requirements.txt                      # Daftar dependensi Python
└── scraping_data/
    ├── scrape_clean.py                   # Skrip scraping FRED & Yahoo Finance + pembersih bad-tick
    ├── analisis.py                       # Skrip analisis statistik OLS, uji asumsi klasik & XGBoost
    ├── export_excel.py                   # Skrip ekspor dataset & hasil uji ke workbook Excel 7 sheet
    ├── dataset_final_clean.csv           # Dataset bersih harian (2021-2026, 1.550 observasi)
    ├── dataset_final_clean.xlsx          # Workbook Excel rapi (Dataset + 6 tab hasil uji statistik)
    └── hasil_olah/                       # Output grafik (.png) dan tabel hasil uji (.csv / .txt)
```

---

## Cara Menjalankan secara Lokal
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

cd scraping_data
python scrape_clean.py --clean-only
python analisis.py
```
