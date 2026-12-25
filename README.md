# Analisis Pengaruh Kebijakan Suku Bunga The Fed, Indeks Dolar AS (DXY), dan Yield Obligasi AS 10 Tahun terhadap Nilai Tukar USD/IDR Periode 2021–2026 Menggunakan Regresi Linear Berganda dan XGBoost

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/GaassXX/Pengaruh_Makro_AS_USD-IDR/blob/main/analisis_usd_idr_colab.ipynb)

### Mata Kuliah: Statistik — Kelompok 8
| NIM | Nama Anggota |
| :--- | :--- |
| `20240801119` | **Fadhil Afiq Badruzzaman** |
| `20240801187` | **Rizqi Bagas Wicaksono** |
| `20240801047` | **Zefhana Ananda** |

---

Repositori proyek **UAS Statistik** yang menganalisis pengaruh indikator moneter dan pasar keuangan Amerika Serikat terhadap nilai tukar Rupiah (`USD/IDR`) periode **2021–2026** menggunakan **Regresi Linear Berganda (OLS)** dan **XGBoost Regressor**.

---

## Pemenuhan Struktur Soal Proyek UAS Statistik

### 1. Bidang Profesi Terkait & Alasan Ketertarikan
* **Bidang Profesi:** *Financial Data Analyst*, *Quantitative Researcher*, serta *Treasury & FX Risk Analyst* (di sektor perbankan, *fintech*, perusahaan ekspor-impor, dan manajemen risiko korporasi).
* **Alasan Ketertarikan:** Pergerakan nilai tukar `USD/IDR` berdampak langsung terhadap biaya impor bahan baku industri, pengadaan infrastruktur teknologi (*cloud server* & perangkat keras IT), hingga stabilitas harga domestik. Kelompok kami tertarik mempraktikkan bagaimana profesi *Data Analyst* di bidang keuangan memadukan **Statistik Inferensial (Regresi & Uji Hipotesa OLS)** dengan **Algoritma Machine Learning (XGBoost)** untuk menganalisis dan memprediksi arah pergerakan nilai tukar.

### 2. Pemilihan Masalah & Tujuan Penyelesaian Masalah
* **Masalah yang Diteliti:** Depresiasi dan fluktuasi nilai tukar Rupiah terhadap Dolar AS (`USD/IDR`) dari kisaran Rp13.800 hingga menembus Rp18.400 selama siklus kebijakan moneter The Fed periode 2021–2026.
* **Tujuan Penyelesaian Masalah:**
  1. Mengukur secara statistik pengaruh simultan dan parsial kebijakan suku bunga The Fed (`Fed_Rate`), Indeks Dolar AS (`DXY`), dan *Yield* Obligasi AS 10 Tahun (`US10Y`) terhadap perubahan nilai tukar `USD/IDR`.
  2. Memodelkan dan membandingkan akurasi prediksi pergerakan nilai tukar `USD/IDR` antara **Regresi Linear Berganda (OLS)** dan algoritma **XGBoost Regressor** terhadap tolok ukur pasar (*Baseline Kurs Kemarin*).

### 3. Lingkup Data & Kriteria Data yang Direncanakan
* **Lingkup Data:** Data sekunder deret waktu (*time-series*) harian selama **6 tahun (4 Januari 2021 – 18 Desember 2026, $N = 1.550$ hari kerja)** yang mencakup empat variabel makro-finansial (`USD_IDR`, `Fed_Rate`, `DXY`, `US10Y`).
* **Kriteria Data yang Direncanakan:**
  1. Bersumber dari institusi keuangan resmi dan publik (**FRED Federal Reserve Bank of St. Louis** & **Yahoo Finance**).
  2. Bertipe numerik kontinu harian tanpa nilai kosong (*0 missing values*) dan tersinkronisasi pada kalender hari kerja perdagangan valas.
  3. Bebas dari kuotasi anomali sesaat (*bad-tick/glitch* > 1,7% terhadap median lokal 31 hari).
  4. Tersinkronisasi secara zona waktu perdagangan (penutupan pasar AS sesi $t-1$ dipasangkan terhadap perubahan kurs Rupiah sesi $t$).

### 4. Tata Cara Pengolahan Data yang Direncanakan
1. **Pencarian Data (*Web Scraping* Manual dengan Python):** Penarikan otomatis tanpa pustaka pembungkus (*wrapper*) instan, menggunakan Python `requests` + `BeautifulSoup` (ekstraksi metadata HTML & CSV dari FRED) serta `requests` + parsing JSON manual (dari *endpoint* grafik Yahoo Finance) di `src/scrape_clean.py`.
2. **Pembersihan Data (*Data Cleaning* Sesuai Kriteria):** Konversi tipe numerik & tanggal, penyatuan kalender kerja (*left-merge* & *forward-fill* hari libur), penghapusan duplikat/nilai kosong, serta koreksi 18 titik *bad-tick* harian menggunakan interpolasi linear.
3. **Pengolahan Data Statistik & Algoritma Khusus (`src/analisis.py`):**
   * Statistik Deskriptif & Analisis **Korelasi Pearson** (Level vs *First Difference*).
   * Uji Stasioneritas (**ADF Test**) & **4 Uji Asumsi Klasik** (Normalitas, Multikolinearitas VIF, Heteroskedastisitas Breusch-Pagan, Autokorelasi Durbin-Watson & Breusch-Godfrey + koreksi **Newey-West HAC**).
   * **Regresi Linear Berganda & Pengujian Hipotesa** (Uji F simultan & Uji t/z parsial pada Model 2 *First Difference + HAC*).
   * **Pemodelan Algoritma Khusus XGBoost Regressor** vs OLS (evaluasi *Train* 80% : *Test* 20% menggunakan `RMSE`, `MAE`, `MAPE`, $R^2$, dan $R^2_\Delta$).
4. **Penarikan Kesimpulan:** Menarik kesimpulan kausalitas dari model regresi stasioner (Model 2) dan kesimpulan prediktif dari perbandingan melawan *Baseline Kurs Kemarin*.

### 5. Bukti Hasil Web Scraping Python & Data Cleaning (*Before vs After*)
| Tahap & Nama File | Sumber Scraping Python | Jumlah Baris | Kondisi Data |
| :--- | :--- | :---: | :--- |
| `fed_rate_raw.csv` *(Mentah)* | `requests` + `BeautifulSoup` $\to$ FRED (`DFF`) | 2.178 baris | Termasuk hari Sabtu–Minggu (kalender penuh) |
| `us10y_raw.csv` *(Mentah)* | `requests` + `BeautifulSoup` $\to$ FRED (`DGS10`) | 1.555 baris | Terdapat nilai kosong pada hari libur obligasi AS |
| `dxy_raw.csv` *(Mentah)* | `requests` (JSON manual) $\to$ Yahoo (`DX-Y.NYB`) | 1.500 baris | Kalender hari bursa berjangka AS |
| `usdidr_raw.csv` *(Mentah)* | `requests` (JSON manual) $\to$ Yahoo (`USDIDR=X`) | 1.551 baris | Terdapat 18 titik *bad-tick/glitch* kuotasi harian |
| **`dataset_final_clean.csv` *(Bersih)*** | **Hasil Merge & Cleaning Sesuai Kriteria** | **1.550 baris** | **Seragam, 0 *missing value*, 18 *glitch* terkoreksi** |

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

## Kesimpulan Akhir Penelitian
Berdasarkan seluruh tahapan pengolahan data, pengujian asumsi klasik, pengujian hipotesa regresi, dan evaluasi algoritma *machine learning* pada data periode 2021–2026 ($N = 1.550$ hari kerja), ditarik empat kesimpulan utama:

1. **Kaidah Pengolahan Data Deret Waktu:** Seluruh variabel penelitian tidak stasioner pada tingkat *level* (Uji ADF $p > 0,22$) sehingga regresi OLS pada data *level* menghasilkan regresi lancung (*spurious regression*) dengan tanda koefisien yang terbalik. Transformasi ke ***First Difference* ($\Delta$)** disertai penyesuaian zona waktu pasar AS ($t-1 \to t$) dan koreksi *standard error* robust **Newey-West (HAC)** terbukti menghasilkan model inferensi yang valid, stasioner, bebas multikolinearitas (VIF `1,00`–`1,15`), serta homoskedastis (Breusch-Pagan $p = 0,1656$).
2. **Pengaruh Indikator Moneter & Pasar Keuangan AS terhadap Rupiah:** Berdasarkan **Model 2 (OLS *First Difference* + HAC)**, ketiga variabel bebas secara simultan berpengaruh signifikan terhadap perubahan nilai tukar `USD/IDR` (Uji F $p < 0,001$; $R^2 = 13,80\%$). Secara parsial, penguatan **Indeks Dolar AS / `DXY` (+Rp56,70 per poin, $p < 0,001$)** dan kenaikan ***Yield* Obligasi AS 10 Tahun / `US10Y` (+Rp71,91 per 1%, $p = 0,0249$)** berpengaruh positif dan signifikan melemahkan Rupiah, sedangkan perubahan harian **Suku Bunga The Fed (`Fed_Rate`)** tidak berpengaruh langsung ($p = 0,5386$) karena ekspektasi kebijakan The Fed ditransmisikan secara tidak langsung melalui pergerakan harian pasar obligasi (`US10Y`) dan pasar valas (`DXY`).
3. **Komparasi Regresi Linear Berganda (OLS) vs XGBoost:** Algoritma berbasis pohon seperti **XGBoost** tidak dapat digunakan langsung pada data *level* non-stasioner karena keterbatasan ekstrapolasi di luar rentang data latih ($R^2 = -6,80$). Namun setelah ditransformasi ke kerangka stasioner ($\Delta + \text{Lag}$) dan diadu secara jujur melawan *Baseline Naif Kurs Kemarin* (RMSE Rp71,41; $R^2_\Delta \approx 0\%$), **XGBoost menjadi model prediksi paling akurat** (**RMSE Rp66,62**, **MAPE 0,25%**, **$R^2_\Delta = 12,38\%$**), mengungguli **OLS Dinamis** (**RMSE Rp67,53**, **MAPE 0,26%**, **$R^2_\Delta = 9,96\%$**), sekaligus mengonfirmasi `d_DXY_lag1` (`31,79%`) sebagai prediktor terpenting.
4. **Implikasi bagi Profesi *Financial Data Analyst & FX Risk Analyst*:** Dalam memitigasi risiko pelemahan kurs Rupiah (seperti perencanaan biaya impor atau infrastruktur IT berdenominasi Dolar), praktisi disarankan menjadikan lonjakan harian **`DXY`** dan **`US10Y`** sesi penutupan pasar AS sebagai indikator peringatan dini (*early warning signal*) tanpa harus menunggu pengumuman rapat FOMC, serta memadukan **OLS** untuk mengukur sensitivitas dampak Rupiah dan **XGBoost terstasionerkan** untuk prediksi jangka pendek.

---

## Struktur Repositori
```text
├── README.md
├── requirements.txt                      # Daftar dependensi Python
├── analisis_usd_idr_colab.ipynb          # Notebook interaktif siap jalan di Google Colab
├── src/
│   ├── scrape_clean.py                   # Skrip scraping FRED & Yahoo Finance + pembersih bad-tick
│   ├── analisis.py                       # Skrip analisis statistik OLS, uji asumsi klasik & XGBoost
│   └── export_excel.py                   # Skrip ekspor dataset & hasil uji ke workbook Excel 7 sheet
├── data/
│   ├── raw/                              # Data mentah hasil scraping (fed_rate, us10y, dxy, usdidr)
│   └── processed/                        # dataset_final_clean.csv (1.550 observasi) & .xlsx (7 sheet)
├── output/
│   ├── figures/                          # Grafik hasil analisis (.png)
│   └── tables/                           # Tabel hasil uji statistik (.csv / .txt)
└── docs/
    ├── panduan.md                        # Referensi detail hasil analisis & metodologi UAS
    ├── slide_presentasi.md               # Skrip bicara 10 slide (dibagi 3 anggota), bedah grafik, kamus angka & Q&A
    ├── ringkasan_presentasi.md           # Ringkasan daftar output untuk presentasi
    └── scraping.md                       # Penjelasan terukur web scraping, cleaning, dan panduan demo
```

---

## Cara Menjalankan secara Lokal
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

python src/scrape_clean.py --clean-only   # hapus --clean-only untuk scraping ulang
python src/analisis.py
python src/export_excel.py
```
