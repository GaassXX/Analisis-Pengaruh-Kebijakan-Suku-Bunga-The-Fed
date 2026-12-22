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

### Slide 1 — Judul & Tujuan Penelitian
* **Poin Slide:**
  1. Menguji pengaruh simultan (Uji F) dan parsial (Uji t) dari Suku Bunga The Fed (`Fed_Rate`), Indeks Dolar AS (`DXY`), dan Yield Obligasi AS 10 Tahun (`US10Y`) terhadap kurs `USD/IDR` (2021–2026).
  2. Membandingkan akurasi prediksi pendekatan parametrik (**Regresi Linear Berganda / OLS**) vs *machine learning* non-parametrik (**XGBoost Regressor**).
* **Cara Ngomong:** *"Penelitian ini menggabungkan dua sudut pandang: **statistik inferensial (OLS)** untuk menguji hipotesis pengaruh variabel moneter AS terhadap Rupiah, dan **machine learning (XGBoost)** untuk menguji seberapa akurat kurs Rupiah dapat diprediksi pada periode 2025–2026."*

---

### Slide 2 — Data & Pembersihan Data (*Data Preprocessing*)
* **Sumber Data Resmi** (`scraping_data/scrape_clean.py`):
  * **FRED (Federal Reserve Economic Data):** `DFF` (`Fed_Rate`) dan `DGS10` (`US10Y`).
  * **Yahoo Finance:** `DX-Y.NYB` (`DXY`) dan `USDIDR=X` (`USD_IDR`).
* **Periode:** 4 Januari 2021 – 18 Desember 2026 (**$N = 1.550$ hari kerja**).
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

### Slide 4 — Analisis Korelasi Pearson (Jangka Panjang vs Harian)
*(Tampilkan grafik `02_heatmap_korelasi.png`)*
* **Pada Data Level (Tren Jangka Panjang):** `USD_IDR` berkorelasi positif paling kuat dengan **`US10Y` ($r = +0.82$)**, diikuti `Fed_Rate` ($r = +0.57$) dan `DXY` ($r = +0.30$).
* **Pada Data Perubahan Harian ($\Delta$, Sesi AS $t-1 \to$ Rupiah $t$):** Pergerakan harian Rupiah paling sensitif terhadap lonjakan **`DXY` semalam ($r = +0.37$)** dan **`US10Y` semalam ($r = +0.18$)**, sedangkan `Fed_Rate` harian korelasinya kecil ($r = +0.04$) karena suku bunga The Fed hanya berubah saat rapat FOMC (~8 kali setahun).

---

### Slide 5 — Uji Stasioneritas (ADF) & 4 Uji Asumsi Klasik OLS
*(Tampilkan grafik `05_diagnostik_asumsi_klasik.png` & data dari `scraping_data/hasil_olah/uji_asumsi_klasik.txt`)*

| Uji Statistik | Hasil pada OLS Level | Hasil pada OLS First Difference ($\Delta$) | Kesimpulan & Solusi |
| :--- | :--- | :--- | :--- |
| **1. Stasioneritas (ADF)** | $p > 0.22$ (Tidak Stasioner) | **$p = 0.0000$ (Semua Stasioner)** | Transformasi $\Delta$ menghilangkan akar unit (*spurious regression*). |
| **2. Multikolinearitas (VIF)** | VIF `1.89` – `4.78` (< 10) | **VIF `1.00` – `1.15` (< 10)** | **Lolos**, bebas multikolinearitas. |
| **3. Heteroskedastisitas (Breusch-Pagan)** | $p = 0.0000$ (Ada Hetero) | **$p = 0.1656$ (> 0.05, Homoskedastis)** | **Lolos** di model $\Delta$ + diperkuat *Robust Standard Error* **HAC**. |
| **4. Autokorelasi (Durbin-Watson)** | $\text{DW} = 0.071$ (Autokorelasi Berat) | **$\text{DW} = 2.467$ (Mendekati 2.0)** | Autokorelasi tren teratasi lewat *differencing* & koreksi **Newey-West HAC**. |
| **5. Normalitas (Jarque-Bera)** | Kurtosis `3.33` ($p = 0.027$) | Kurtosis `7.80` (Ekor gemuk khas finansial) | Berdasarkan *Central Limit Theorem* ($N = 1.550 \gg 30$), estimator OLS tetap valid & konsisten. |

---

### Slide 6 — Hasil Uji Hipotesis Regresi Linear Berganda (OLS)
*(Sumber: `scraping_data/hasil_olah/ringkasan_uji_hipotesis.csv` — fokus utama pada **Model Stasioner First Difference + HAC**)*

$$\Delta \text{USD\_IDR}_t = 2.05 + 30.10\,\Delta\text{Fed\_Rate}_{t-1} + 56.70\,\Delta\text{DXY}_{t-1} + 71.91\,\Delta\text{US10Y}_{t-1}$$

* **Uji F (Simultan):** *p-value* = **`0.0000` (< 0.05)** $\rightarrow$ Ketiga variabel makro AS secara bersama-sama berpengaruh signifikan terhadap perubahan kurs Rupiah ($R^2$ perubahan harian = `13,80%`; sedangkan pada persamaan *Level* jangka panjang $R^2 = 85,77\%$).
* **Uji t / z-stat (Parsial dengan Robust HAC):**
  1. **`DXY` ($\beta = +56,70$, $p = 0.0000$ — Signifikan):** Setiap Indeks Dolar AS menguat **1 poin** di sesi New York, kurs Rupiah keesokan harinya melemah rata-rata **Rp56,70**.
  2. **`US10Y` ($\beta = +71,91$, $p = 0.0249$ — Signifikan):** Setiap *yield* obligasi AS 10 tahun naik **1 poin persentase (100 bps)**, kurs Rupiah melemah tambahan **Rp71,91** (di jangka panjang *Level*, `US10Y` juga paling dominan dengan $z = 21,56$).
  3. **`Fed_Rate` ($\beta = +30,10$, $p = 0.5386$ — Tidak Signifikan secara harian):** Bertanda positif sesuai teori, namun tidak signifikan secara harian karena pasar keuangan sudah mengantisipasi (*priced-in*) ekspektasi bunga The Fed lebih dulu melalui pergerakan `US10Y` dan `DXY`.

---

### Slide 7 — Mengapa Model Prediksi Statis Gagal? (Temuan Kritis)
*(Tampilkan Panel A dari grafik `03_prediksi_vs_aktual.png`)*
* Saat membagi data **80% Train (2021 – Okt 2025)** dan **20% Test (Okt 2025 – Des 2026)** menggunakan model statis ($Y_t = f(X_t)$ tanpa *differencing/lag*):
  * **OLS Statis:** RMSE = Rp1.105 | $R^2 = -2.40$
  * **XGBoost Statis:** RMSE = Rp1.673 | $R^2 = -6.80$
* **Penjelasan Statistik ke Dosen:** Algoritma pohon keputusan seperti **XGBoost tidak bisa melakukan ekstrapolasi** di luar nilai maksimum data *Train* (**Rp17.052**). Ketika kurs aktual di tahun 2026 menembus **Rp18.427**, prediksi XGBoost tertahan di bawah batas data latih.

---

### Slide 8 — Hasil Perbaikan Model Time-Series: OLS vs XGBoost
*(Tampilkan Panel B dari grafik `03_prediksi_vs_aktual.png` dan tabel `scraping_data/hasil_olah/perbandingan_model.csv`)*

Dengan memodelkan perubahan stasioner ($\Delta Y_t$) + fitur *lag* historis lalu merekonstruksi kurs ($\hat{Y}_t = Y_{t-1} + \widehat{\Delta Y}_t$):

| Model & Pendekatan | RMSE (Rp) | MAE (Rp) | MAPE (%) | $R^2$ (Data Test) |
| :--- | :---: | :---: | :---: | :---: |
| OLS *(Statis - Level)* | 1.105,00 | 1.024,17 | 5,82% | -2,4023 |
| XGBoost *(Statis - Level)* | 1.673,24 | 1.524,57 | 8,64% | -6,8011 |
| **OLS *(Time-Series $\Delta$ + Lag)*** | **67,53** | **45,05** | **0,26%** | **0,9873** |
| **XGBoost *(Time-Series $\Delta$ + Lag)*** | **66,62** | **44,05** | **0,25%** | **0,9876** |

* **Kesimpulan Komparasi:** Setelah data dibuat stasioner dengan *first difference* dan fitur *lag*, kesalahan tebakan turun drastis dari ~Rp1.500 menjadi hanya **~Rp44 per Dolar (meleset 0,25%)**, dan **XGBoost mengungguli OLS** pada seluruh metrik evaluasi!

---

### Slide 9 — Feature Importance XGBoost
*(Tampilkan grafik `04_feature_importance.png`)*
* Urutan variabel terpenting menurut XGBoost (*Time-Series*):
  1. **`d_DXY_lag1` (`31,79%`):** Perubahan Indeks Dolar AS sesi pasar AS sebelumnya — **konsisten 100% dengan hasil Uji t OLS**!
  2. **`d_USD_IDR_lag1` (`14,79%`):** Momentum perubahan kurs Rupiah hari sebelumnya.
  3. **`Fed_Rate_lag1` (`9,91%`) & `d_US10Y_lag1` (`9,69%`):** Rezim tingkat suku bunga The Fed dan perubahan *yield* obligasi AS 10 tahun.

---

### Slide 10 — Kesimpulan Akhir
1. **Pengaruh Makro AS (OLS):** Secara jangka panjang tren kurs Rupiah paling erat bergerak bersama *Yield* Obligasi AS 10 Tahun (`US10Y`, $r = 0.82$), sedangkan pada fluktuasi harian yang stasioner, penguatan **`DXY` (+Rp56,70/poin)** dan kenaikan **`US10Y` (+Rp71,91/%)** berpengaruh positif dan signifikan melemahkan Rupiah.
2. **Perbandingan Metode (OLS vs XGBoost):** Pada data *level* non-stasioner yang menembus rekor baru, XGBoost gagal melakukan ekstrapolasi ($R^2 < 0$). Namun setelah ditransformasi menjadi deret waktu stasioner ($\Delta + \text{Lag}$), **XGBoost menjadi model terbaik** dengan **MAPE 0,25%**, **RMSE Rp66,62**, dan **$R^2 = 0.9876$**, sedikit lebih unggul dibanding OLS (**MAPE 0,26%**, **$R^2 = 0.9873$**).

---

## Contekan Tanya-Jawab Dosen (Q&A Cheat-Sheet)

* **Tanya 1: *"Kenapa di regresi OLS Level tadi koefisien Fed Rate dan DXY malah negatif, padahal korelasinya positif?"***
  * **Jawab:** *"Karena pada data Level, keempat variabel tidak stasioner (terbukti dari Uji ADF $p > 0.05$ dan Durbin-Watson `0.071`), ditambah korelasi `Fed_Rate` dan `US10Y` sangat tinggi (`0.88`) serta adanya penurunan bunga The Fed di 2025–2026 saat Rupiah tetap melemah. Itu gejala regresi lancung (*spurious regression*). Begitu kami stasionerkan menggunakan *First Difference* dan disesuaikan zona waktu pasar AS ($t-1$), seluruh tanda koefisien menjadi **positif** sesuai teori ekonomi, bebas heteroskedastisitas ($p = 0.1656$), dan bebas multikolinearitas ($\text{VIF} \approx 1.1$)."*
* **Tanya 2: *"Kenapa pakai dua metode sekaligus (OLS dan XGBoost)? Apa bedanya?"***
  * **Jawab:** *"Keduanya saling melengkapi, Pak/Bu. **OLS** unggul untuk **uji hipotesis & interpretasi kausalitas** (kita tahu persis berapa Rupiah kurs berubah per 1 poin DXY beserta *p-value*-nya), sedangkan **XGBoost** unggul untuk **akurasi prediksi non-linear** setelah data distasionerkan, plus memberikan *Feature Importance* yang ternyata memvalidasi temuan OLS bahwa `DXY` sesi semalam adalah penggerak harian nomor satu."*
* **Tanya 3: *"Kenapa Fed Rate tidak signifikan di model harian, berarti kebijakan The Fed tidak berpengaruh ke Rupiah?"***
  * **Jawab:** *"Tetap berpengaruh secara tidak langsung, Pak/Bu. Suku bunga acuan The Fed hanya diubah beberapa kali dalam setahun saat rapat FOMC, sedangkan pelaku pasar obligasi dan valas bereaksi setiap hari mendahului rapat FOMC. Ekspektasi kebijakan The Fed tersebut langsung tercermin pada pergerakan harian `US10Y` (korelasi `0.88` dengan `Fed_Rate`) dan `DXY`, sehingga efek hariannya diserap oleh `US10Y` dan `DXY`."*
