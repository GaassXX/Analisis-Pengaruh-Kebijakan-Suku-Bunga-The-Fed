# Panduan Presentasi & Hasil Lengkap UAS Statistik
**Judul:** *Analisis Pengaruh Kebijakan Suku Bunga The Fed, Indeks Dolar AS (DXY), dan Yield Obligasi AS 10 Tahun terhadap Nilai Tukar USD/IDR Periode 2021–2026 Menggunakan Regresi Linear Berganda dan XGBoost*

> **Tips:** Seluruh file gambar (`.png`) dan tabel angka (`.csv` / `.txt`) siap pakai untuk PowerPoint sudah tersimpan di folder `scraping_data/hasil_olah/`. Di bawah ini adalah **susunan 10 slide presentasi** lengkap dengan **kalimat penjelasan lisan** dan **jawaban pertanyaan jebakan dosen**.

---

## Galeri Grafik Baru (Siap Masuk PPT)

![Pergerakan 4 Variabel Penelitian (2021-2026)](scraping_data/hasil_olah/01_tren_4_variabel.png)

![Heatmap Korelasi Pearson: Level vs First Difference](scraping_data/hasil_olah/02_heatmap_korelasi.png)

![Diagnostik 4 Uji Asumsi Klasik OLS](scraping_data/hasil_olah/05_diagnostik_asumsi_klasik.png)

![Komparasi Prediksi OLS vs XGBoost: Statis vs Time-Series](scraping_data/hasil_olah/03_prediksi_vs_aktual.png)

![Feature Importance XGBoost](scraping_data/hasil_olah/04_feature_importance.png)

---

## Struktur 10 Slide Presentasi UAS & Cara Menjelaskannya

### Slide 1 — Bidang Profesi, Tujuan & Tata Cara Pengolahan Data
* **Bidang Profesi & Alasan Ketertarikan:** *Financial Data Analyst* / *Treasury & FX Risk Analyst* — kami tertarik karena fluktuasi `USD/IDR` berdampak langsung pada biaya impor, harga infrastruktur teknologi (*cloud/hardware*), dan risiko bisnis, sehingga membutuhkan perpaduan uji statistik (OLS) dan algoritma prediksi (XGBoost).
* **Poin Tujuan Penyelesaian Masalah:**
  1. Menguji pengaruh simultan (Uji F) dan parsial (Uji t) dari Suku Bunga The Fed (`Fed_Rate`), Indeks Dolar AS (`DXY`), dan Yield Obligasi AS 10 Tahun (`US10Y`) terhadap perubahan nilai tukar `USD/IDR` (2021–2026).
  2. Membandingkan akurasi prediksi pendekatan parametrik (**Regresi Linear Berganda / OLS**) vs algoritma khusus (**XGBoost Regressor**) dengan tolok ukur objektif (*Baseline Kurs Kemarin*).
* **Tata Cara Pengolahan Data yang Direncanakan:** *Web Scraping Python (`requests` & `yfinance`)* $\to$ *Data Cleaning Sesuai Kriteria* $\to$ *Korelasi Pearson & 4 Uji Asumsi Klasik* $\to$ *Uji Hipotesa Regresi OLS & Algoritma XGBoost* $\to$ *Penarikan Kesimpulan*.

---

### Slide 2 — Lingkup, Kriteria Data, Web Scraping Python & Data Cleaning
* **Lingkup & Kriteria Data:** Data sekunder deret waktu harian 6 tahun (**4 Januari 2021 – 18 Desember 2026**, **$N = 1.550$ hari kerja**), numerik kontinu tanpa nilai kosong, bebas anomali *bad-tick*, dan tersinkronisasi zona waktu. *(Catatan `US10Y`: "10 Tahun" adalah tenor surat utang acuan global yang diperdagangkan harian).*
* **Bukti Web Scraping Python & Data Cleaning (`scraping_data/scrape_clean.py`):**
  * Data mentah hasil *scraping* memiliki jumlah baris berbeda (`fed_rate_raw.csv`: 2.178 baris; `us10y_raw.csv`: 1.555 baris; `dxy_raw.csv`: 1.500 baris; `usdidr_raw.csv`: 1.551 baris + 18 *glitch*).
  * Setelah *Data Cleaning* sesuai kriteria (*merge* hari kerja, *forward-fill* libur, koreksi 18 *bad-tick* >1,7% dari median 31 hari) dihasilkan **`dataset_final_clean.csv` (1.550 baris seragam, 0 *missing value*)**.
* **Tahap *Cleaning* Penting:**
  1. *Forward-fill* untuk menyamakan hari libur pasar AS & Indonesia.
  2. Pembersihan **18 titik *bad tick/glitch* kuotasi harian** Yahoo Finance (>1,7% lonjakan sesaat menyimpang dari median lokal 31 hari) menggunakan interpolasi linear.
  3. **Penyesuaian Zona Waktu (*Time-Zone Alignment*):** Pasar Rupiah tutup pukul 16.00 WIB sebelum pasar New York buka malam harinya, sehingga perubahan harian kurs Rupiah hari ke-$t$ ($\Delta \text{USD/IDR}_t$) merespons perubahan pasar AS sesi semalam ($\Delta X_{t-1}$).

---

### Slide 3 — Statistik Deskriptif & Tren Pergerakan 4 Variabel
*(Tampilkan grafik `01_tren_4_variabel.png` dan tabel dari `scraping_data/hasil_olah/00_statistik_deskriptif.csv`)*

| Variabel | $N$ | Mean | Std. Dev | Min | Median | Max |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **USD_IDR (Rp)** | 1.550 | 15.699,52 | 1.131,38 | 13.828,14 | 15.584,95 | 18.427,90 |
| **Fed_Rate (%)** | 1.550 | 3,31 | 1,95 | 0,05 | 3,88 | 5,33 |
| **DXY (Poin)** | 1.550 | 100,87 | 5,05 | 89,44 | 101,57 | 114,11 |
| **US10Y (%)** | 1.550 | 3,57 | 1,15 | 0,93 | 4,06 | 5,31 |

* **Insight Penting di Slide:** Kurs Rupiah mengalami tren depresiasi bertahap dari Rp13.828 (awal 2021) hingga Rp18.427 (akhir 2026). Menariknya, pada periode *Test* (akhir 2025–2026), **walaupun The Fed sudah menurunkan suku bunga dari puncak 5,33% ke kisaran 3,88–4,14%, yield obligasi `US10Y` bertahan tinggi (~5%) dan Rupiah tetap melemah**.

---

### Slide 4 — Analisis Korelasi Pearson (Deskriptif Level vs Perubahan Harian Stasioner)
*(Tampilkan grafik `02_heatmap_korelasi.png`)*
* **Korelasi Data Level (Gambaran Tren Historis — Perlu Diwaspadai Non-Stasioner):** Secara deskriptif tampak `USD_IDR` bergerak searah dengan `US10Y` ($r = +0.82$), `Fed_Rate` ($r = +0.57$), dan `DXY` ($r = +0.30$), namun korelasi pada data level yang sama-sama memiliki tren naik tidak boleh langsung disimpulkan sebagai kausalitas sebelum diuji stasioneritasnya.
* **Korelasi Data Perubahan Harian ($\Delta$, Sesi AS $t-1 \to$ Rupiah $t$ — Stasioner & Valid):** Pergerakan harian Rupiah paling kuat berkorelasi positif dengan perubahan **`DXY` semalam ($r = +0.37$)** dan **`US10Y` semalam ($r = +0.18$)**, sedangkan `Fed_Rate` harian korelasinya kecil ($r = +0.04$) karena bunga acuan The Fed hanya berubah saat rapat FOMC (~8 kali setahun).

---

### Slide 5 — Uji Stasioneritas (ADF) & 4 Uji Asumsi Klasik OLS
*(Tampilkan grafik `05_diagnostik_asumsi_klasik.png` & data dari `scraping_data/hasil_olah/uji_asumsi_klasik.txt`)*

| Uji Statistik | Model 1: OLS Level *(Diagnostik)* | **Model 2: OLS First Difference ($\Delta$) *(Model Utama)*** | Kesimpulan & Penanganan |
| :--- | :--- | :--- | :--- |
| **1. Stasioneritas (ADF)** | $p > 0.22$ (Tidak Stasioner) | **$p = 0.0000$ (Semua Stasioner)** | Model 1 gugur sebagai dasar inferensi; **Model 2 sah dipakai**. |
| **2. Multikolinearitas (VIF)** | VIF `1.89` – `4.78` (< 10) | **VIF `1.00` – `1.15` (< 10)** | **Lolos**, bebas multikolinearitas. |
| **3. Heteroskedastisitas (Breusch-Pagan)** | $p = 0.0000$ (Ada Hetero) | **$p = 0.1656$ (> 0.05, Homoskedastis)** | **Lolos** homoskedastisitas pada Model 2. |
| **4. Autokorelasi (DW & Breusch-Godfrey)** | $\text{DW} = 0.071$, BG $p = 0.0000$ | **$\text{DW} = 2.467$, namun BG $p = 0.0000$** | Autokorelasi positif tren hilang, namun **autokorelasi sisa ditangani dengan HAC (Newey-West)**. |
| **5. Normalitas (Jarque-Bera)** | Kurtosis `3.33` ($p = 0.027$) | Kurtosis `7.80` (Ekor gemuk khas finansial) | Berdasarkan *Central Limit Theorem* ($N = 1.548 \gg 30$), estimator OLS tetap konsisten & asimtotik normal. |

---

### Slide 6 — Hasil Uji Hipotesis Regresi Linear Berganda (Dasar Kesimpulan: Model 2 First Difference + HAC)
*(Sumber: `scraping_data/hasil_olah/ringkasan_uji_hipotesis.csv` — **Model 2 ditetapkan sebagai satu-satunya dasar kesimpulan uji hipotesis**, sedangkan OLS Level hanya pembanding diagnostik non-stasioner)*

$$\Delta \text{USD\_IDR}_t = 2.05 + 30.10\,\Delta\text{Fed\_Rate}_{t-1} + 56.70\,\Delta\text{DXY}_{t-1} + 71.91\,\Delta\text{US10Y}_{t-1}$$

* **Uji F (Simultan):** *p-value* = **`0.0000` (< 0.05)** $\rightarrow$ Ketiga variabel makro AS secara bersama-sama berpengaruh signifikan terhadap perubahan harian kurs Rupiah dengan **$R^2 = 0,1380$ (13,80%)** *(catatan: untuk data perubahan kurs valas harian yang stasioner, $R^2$ 13,8% tergolong kuat dan bebas dari inflasi $R^2$ semu)*.
* **Uji t / z-stat (Parsial dengan Standard Error Robust HAC):**
  1. **`DXY` ($\beta = +56,70$, $z = 11,87$, $p = 0.0000$ — Signifikan):** Variabel paling dominan; setiap Indeks Dolar AS menguat **1 poin** di sesi New York, kurs Rupiah keesokan harinya melemah rata-rata **Rp56,70**.
  2. **`US10Y` ($\beta = +71,91$, $z = 2,24$, $p = 0.0249$ — Signifikan):** Setiap *yield* obligasi AS 10 tahun naik **1 poin persentase (100 bps)**, kurs Rupiah melemah sebesar **Rp71,91**.
  3. **`Fed_Rate` ($\beta = +30,10$, $z = 0,62$, $p = 0.5386$ — Tidak Signifikan secara langsung):** Bertanda positif sesuai teori ekonomi, namun tidak berpengaruh langsung secara harian karena perubahan suku bunga The Fed sudah diantisipasi (*priced-in*) lebih dulu oleh pasar melalui kenaikan `US10Y` dan `DXY`.

---

### Slide 7 — Mengapa Model Prediksi Statis Gagal? (Temuan Kritis)
*(Tampilkan Panel A dari grafik `03_prediksi_vs_aktual.png`)*
* Saat membagi data **80% Train (2021 – Okt 2025)** dan **20% Test (Okt 2025 – Des 2026)** menggunakan model statis ($Y_t = f(X_t)$ tanpa *differencing/lag*):
  * **OLS Statis:** RMSE = Rp1.105 | $R^2 = -2.40$
  * **XGBoost Statis:** RMSE = Rp1.673 | $R^2 = -6.80$
* **Penjelasan Statistik ke Dosen:** Algoritma pohon keputusan seperti **XGBoost tidak bisa melakukan ekstrapolasi** di luar nilai maksimum data *Train* (**Rp17.052**). Ketika kurs aktual di tahun 2026 menembus **Rp18.427**, prediksi XGBoost tertahan di bawah batas data latih.

---

### Slide 8 — Komparasi Prediksi Time-Series vs *Baseline Kurs Kemarin* (OLS vs XGBoost)
*(Tampilkan Panel B dari grafik `03_prediksi_vs_aktual.png` dan tabel `scraping_data/hasil_olah/perbandingan_model.csv`)*

Untuk menguji apakah akurasi model benar-benar berasal dari fitur makro AS (dan bukan sekadar "nebeng" angka kurs kemarin), kami menyertakan **`Baseline Naif (Kurs Kemarin)`** ($\hat{Y}_t = Y_{t-1}$, alias menebak perubahan $\widehat{\Delta Y}_t = 0$):

| Model & Pendekatan | RMSE (Rp) | MAE (Rp) | MAPE (%) | $R^2$ (Level) | $R^2_\Delta$ (Perubahan Harian) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| OLS *(Statis - Level)* | 1.105,00 | 1.024,17 | 5,82% | -2,4023 | - |
| XGBoost *(Statis - Level)* | 1.673,24 | 1.524,57 | 8,64% | -6,8011 | - |
| *Baseline Naif (Kurs Kemarin)* | *71,41* | *47,45* | *0,27%* | *0,9858* | *-0,0070 (~0%)* |
| **OLS *(Time-Series $\Delta$ + Lag)*** | **67,53** | **45,05** | **0,26%** | **0,9873** | **0,0996 (10,0%)** |
| **XGBoost *(Time-Series $\Delta$ + Lag)*** | **66,62** | **44,05** | **0,25%** | **0,9876** | **0,1238 (12,4%)** |

* **Cara Menjelaskan dengan Jujur & Tajam di Depan Dosen:**
  1. Secara jujur kami tunjukkan bahwa tingginya $R^2 \approx 0,987$ pada level kurs sebagian besar memang berasal dari sifat *random walk* kurs kemarin (*Baseline Kurs Kemarin* saja sudah menghasilkan **$R^2 = 0,9858$**, **MAPE 0,27%**, dan **RMSE Rp71,41**).
  2. Namun ketika diadu langsung melawan *Baseline Kurs Kemarin* menggunakan metrik **$R^2_\Delta$ (kemampuan menebak perubahan harian $\Delta \text{USD/IDR}_t$)**, *Baseline Kurs Kemarin* bernilai **~0%**, sedangkan **OLS Dinamis mampu menjelaskan 10,0% variasi perubahan harian (RMSE turun ke Rp67,53)** dan **XGBoost Dinamis menjadi yang terbaik dengan menjelaskan 12,4% variasi perubahan harian (RMSE turun ke Rp66,62, pengurangan error ~6,7% dibanding tebakan kurs kemarin)**.

---

### Slide 9 — Feature Importance XGBoost
*(Tampilkan grafik `04_feature_importance.png`)*
* Urutan variabel terpenting menurut XGBoost (*Time-Series*):
  1. **`d_DXY_lag1` (`31,79%`):** Perubahan Indeks Dolar AS sesi pasar AS sebelumnya — **konsisten 100% dengan hasil Uji t pada Model 2 OLS First Difference**!
  2. **`d_USD_IDR_lag1` (`14,79%`):** Momentum koreksi perubahan kurs Rupiah hari sebelumnya.
  3. **`Fed_Rate_lag1` (`9,91%`) & `d_US10Y_lag1` (`9,69%`):** Rezim tingkat suku bunga The Fed dan perubahan *yield* obligasi AS 10 tahun.

---

### Slide 10 — Kesimpulan Akhir (Berbasis Model 2 First Difference & Benchmark Kurs Kemarin)
1. **Kesimpulan Uji Pengaruh (Berdasarkan Model 2 — OLS *First Difference* + HAC):**
   * Secara simultan (Uji F $p < 0.001$), perubahan indikator makro AS berpengaruh signifikan terhadap perubahan harian nilai tukar `USD/IDR` ($R^2 = 13,80\%$).
   * Secara parsial, penguatan **Indeks Dolar AS / `DXY` (+Rp56,70/poin, $p < 0.001$)** dan kenaikan **Yield Obligasi AS 10 Tahun / `US10Y` (+Rp71,91/%, $p = 0.0249$)** berpengaruh positif dan signifikan melemahkan Rupiah, sedangkan perubahan harian **`Fed_Rate` ($p = 0.5386$)** tidak berpengaruh langsung karena telah diantisipasi pasar lewat `US10Y` dan `DXY`.
2. **Kesimpulan Perbandingan Metode Prediksi (OLS vs XGBoost terhadap *Baseline Kurs Kemarin*):**
   * Tanpa transformasi stasioner, XGBoost gagal melakukan ekstrapolasi pada tren level kurs baru ($R^2 < 0$).
   * Pada kerangka *time-series* stasioner ($\Delta + \text{Lag}$), meskipun angka $R^2$ level (~`0,987`) didominasi oleh komponen kurs kemarin (*Baseline* $R^2 = 0,9858$, RMSE Rp71,41), informasi makro AS terbukti memberikan nilai tambah nyata: **XGBoost menjadi model paling akurat** (**RMSE Rp66,62**, **MAPE 0,25%**, **$R^2_\Delta = 12,38\%$**), mengungguli **OLS** (**RMSE Rp67,53**, **MAPE 0,26%**, **$R^2_\Delta = 9,96\%$**) maupun tebakan naif *kurs kemarin*.

---

## Contekan Tanya-Jawab Dosen (Q&A Cheat-Sheet)

* **Tanya 1: *"Kenapa dasar kesimpulannya pakai Model 2 (First Difference) yang $R^2$-nya 13,8%, bukan OLS Level yang $R^2$-nya 85,8%?"***
  * **Jawab:** *"Karena dari Uji Stasioneritas ADF, seluruh data Level tidak stasioner ($p > 0.22$) sehingga angka $R^2 = 85,8\%$ pada OLS Level adalah regresi lancung (*spurious regression*) — terbukti tanda koefisien `Fed_Rate` dan `DXY`-nya terbalik negatif serta melanggar asumsi homoskedastisitas dan autokorelasi ($\text{DW} = 0.071$). Secara kaidah ekonometrika, inferensi hipotesis wajib memakai data stasioner yaitu **Model 2 (First Difference)**, di mana tanda seluruh koefisien positif sesuai teori ekonomi dan untuk data return/perubahan kurs harian, $R^2 = 13,8\%$ itu nyata dan valid."*
* **Tanya 2: *"Di Model First Difference, Durbin-Watson-nya 2,467 tapi Breusch-Godfrey p-value = 0,0000. Berarti masih ada autokorelasi dong?"***
  * **Jawab:** *"Betul Pak/Bu. Transformasi *first difference* sudah menghilangkan autokorelasi positif berat akibat tren non-stasioner (DW naik dari `0,071` ke `2,467`), namun uji Breusch-Godfrey hingga lag ke-5 menunjukkan masih ada autokorelasi sisa (*mean-reversion* jangka pendek). Oleh karena itu, pada Model 2 kami tidak memakai *standard error* OLS biasa, melainkan menangani autokorelasi sisa tersebut dengan **Newey-West Robust Standard Error (HAC)** sehingga *z-stat* dan *p-value* tetap valid."*
* **Tanya 3: *"Itu $R^2$ prediksi 0,9876 tinggi banget, bukannya cuma karena nebeng angka kurs kemarin?"***
  * **Jawab:** *"Tepat sekali Pak/Bu, itu sebabnya kami sengaja menampilkan baris pembanding **Baseline Naif (Kurs Kemarin)** di tabel evaluasi. Tebakan 'kurs hari ini = kurs kemarin' memang sudah menghasilkan $R^2 = 0,9858$ dan RMSE Rp71,41. Namun kalau kita ukur murni kemampuan menebak perubahan hariannya ($R^2_\Delta$), tebakan kurs kemarin nilainya 0%, sedangkan OLS mampu mencapai $R^2_\Delta = 10,0\%$ (RMSE turun ke Rp67,53) dan XGBoost mencapai $R^2_\Delta = 12,4\%$ (RMSE turun ke Rp66,62). Jadi model kami benar-benar mengalahkan *random walk*."*
* **Tanya 4: *"Kenapa Fed Rate tidak signifikan di Model 2, berarti kebijakan The Fed tidak berpengaruh ke Rupiah?"***
  * **Jawab:** *"Tidak berpengaruh secara langsung pada fluktuasi harian, namun berpengaruh secara tidak langsung lewat ekspektasi pasar. Suku bunga The Fed hanya berubah saat rapat FOMC beberapa kali setahun, sedangkan ekspektasi kenaikannya sudah diperdagangkan setiap hari oleh pasar obligasi dan valas lewat lonjakan `US10Y` dan `DXY`."*
