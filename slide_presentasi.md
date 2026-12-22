# Panduan Slide & Skrip Presentasi UAS Statistik — Kelompok 8

**Judul Penelitian:**
*Analisis Pengaruh Kebijakan Suku Bunga The Fed, Indeks Dolar AS (DXY), dan Yield Obligasi AS 10 Tahun terhadap Nilai Tukar USD/IDR Periode 2021–2026 Menggunakan Regresi Linear Berganda dan XGBoost*

**Pembagian Porsi Presentasi (Rata 3 Anggota):**
1. **Fadhil Afiq Badruzzaman (`20240801119`)** $\rightarrow$ **Slide 1 – Slide 3** *(Pembuka, Profesi & Ketertarikan, Lingkup/Kriteria Data, Statistik Deskriptif & Tren)*
2. **Rizqi Bagas Wicaksono (`20240801187`)** $\rightarrow$ **Slide 4 – Slide 6** *(Korelasi Pearson, Uji Stasioneritas & Asumsi Klasik + HAC, Hasil Uji Hipotesis Utama Model 2)*
3. **Zefhana Ananda (`20240801047`)** $\rightarrow$ **Slide 7 – Slide 10** *(Gagalnya Model Statis, Adu Prediksi vs Kurs Kemarin, Feature Importance XGBoost, Kesimpulan Akhir)*

---

## BAGIAN 1: SUSUNAN 10 SLIDE (POIN PPT, GAMBAR & SKRIP BICARA)

---

### SLIDE 1 — Judul, Bidang Profesi & Alasan Ketertarikan
**Pembicara:** Fadhil Afiq Badruzzaman (`20240801119`)

* **a) Poin Siap Salin ke PPT/Canva:**
  * **Kelompok 8 — UAS Statistik:** Fadhil (`20240801119`), Rizqi (`20240801187`), Zefhana (`20240801047`).
  * **Bidang Profesi Terkait:** *Financial Data Analyst* & *Treasury / FX Risk Analyst* (Perbankan, *Fintech*, Korporasi Ekspor-Impor).
  * **Alasan Ketertarikan:** Naik-turunnya kurs `USD/IDR` berdampak langsung ke biaya impor, harga perangkat IT/*cloud server*, dan stabilitas ekonomi domestik.
  * **Tujuan Proyek:** Mengukur pengaruh indikator moneter AS terhadap Rupiah (**Regresi Linear Berganda / OLS**) sekaligus menguji akurasi prediksinya (**OLS vs XGBoost**).
* **b) Visual / Tabel yang Ditempel:**
  * Tidak perlu grafik (cukup halaman judul + ikon/ilustrasi kurs USD/IDR & nama anggota).
* **c) Skrip Bicara ("Cara Ngomong" — Fadhil):**
  > *"Selamat pagi/siang Bapak/Ibu Dosen dan teman-teman, kami dari Kelompok 8 bersama saya Fadhil, lalu Rizqi dan Zefhana. Di proyek UAS Statistik ini kami mengangkat bidang profesi **Financial Data Analyst dan FX Risk Analyst**. Kenapa kami tertarik sama bidang ini? Karena kurs Dolar ke Rupiah itu efeknya dekat banget sama kita — mulai dari biaya perusahaan bayar server cloud, harga barang impor elektronik, sampai risiko bisnis. Nah, di sini kami pengen mempraktikkan gimana seorang Data Analyst memakai **Regresi Linear Berganda** buat menguji pengaruh kebijakan moneter AS ke Rupiah, sekaligus membandingkannya dengan algoritma machine learning **XGBoost** untuk prediksi."*

---

### SLIDE 2 — Lingkup, Kriteria & Pembersihan Data
**Pembicara:** Fadhil Afiq Badruzzaman (`20240801119`)

* **a) Poin Siap Salin ke PPT/Canva:**
  * **Lingkup Data:** Deret waktu harian **4 Januari 2021 – 18 Desember 2026** (**$N = 1.550$ hari kerja**), mencakup siklus bunga 0% pasca-pandemi hingga dinamika 2025–2026.
  * **Variabel & Sumber Resmi:** Target `USD_IDR` & fitur `DXY` (Yahoo Finance); fitur `Fed_Rate` (`DFF`) & `US10Y` (`DGS10`) dari **FRED Bank Sentral AS**.
  * **Kriteria Pembersihan Data:** Penyelarasan hari libur (*forward-fill*) + koreksi **18 titik *bad-tick/glitch* harian** Yahoo Finance (>1,7% lonjakan sesaat dari median 31 hari).
  * **Penyesuaian Zona Waktu:** Pasar Jakarta tutup sore sebelum pasar New York buka malam hari $\rightarrow$ perubahan Rupiah hari-$t$ ($\Delta \text{USD/IDR}_t$) merespons pasar AS sesi semalam ($\Delta X_{t-1}$).
* **b) Visual / Tabel yang Ditempel:**
  * Cuplikan 5 baris teratas dari `scraping_data/dataset_final_clean.xlsx` (Sheet `Dataset_Bersih`) atau diagram singkat 3 variabel $X \to Y$.
* **c) Skrip Bicara ("Cara Ngomong" — Fadhil):**
  > *"Untuk datanya, kami ambil data harian resmi selama 6 tahun penuh dari awal 2021 sampai Desember 2026, totalnya 1.550 hari kerja. Suku bunga The Fed dan yield obligasi AS 10 tahun kami tarik dari FRED milik Bank Sentral AS, sedangkan indeks Dolar DXY dan kurs USD/IDR dari Yahoo Finance. Waktu cleaning, kami nemu 18 hari data glitch di Yahoo Finance yang loncat-loncat nggak wajar ratusan Rupiah sehari, jadi sudah kami bersihkan pakai filter median lokal dan interpolasi. Satu hal penting juga: karena pasar Rupiah tutup jam 4 sore WIB sebelum pasar AS buka malamnya, maka perubahan kurs Rupiah hari ini kami pasangkan dengan perubahan pasar AS sesi semalam."*

---

### SLIDE 3 — Statistik Deskriptif & Tren 4 Variabel (2021–2026)
**Pembicara:** Fadhil Afiq Badruzzaman (`20240801119`)

* **a) Poin Siap Salin ke PPT/Canva:**
  * **`USD_IDR`:** Rata-rata **Rp15.699,52** (terendah **Rp13.828,14** di 2021; tertinggi **Rp18.427,90** di akhir 2026).
  * **`Fed_Rate`:** Rata-rata **3,31%** (naik tajam dari **0,05%** hingga puncak **5,33%**, lalu turun ke kisaran **3,88%–4,14%**).
  * **`DXY` & `US10Y`:** DXY rata-rata **100,87 poin** (89,44 – 114,11); Yield `US10Y` rata-rata **3,57%** (0,93% – 5,31%).
  * **Fenomena Penting 2025–2026 (Area Test):** Bunga The Fed sudah turun dari puncaknya, tetapi `US10Y` bertahan tinggi (~5%) dan Rupiah tetap melemah ke level Rp18.000+.
* **b) Visual / Tabel yang Ditempel:**
  * Gambar: `scraping_data/hasil_olah/01_tren_4_variabel.png`
  * Tabel kecil: `scraping_data/hasil_olah/00_statistik_deskriptif.csv`
* **c) Skrip Bicara ("Cara Ngomong" — Fadhil):**
  > *"Nah kalau kita lihat di grafik 4 panel ini, kelihatan jelas ceritanya selama 6 tahun. Dari 2021 kurs Rupiah masih di 13.800-an waktu bunga The Fed hampir nol persen, lalu ikut naik seiring The Fed menaikkan bunga sampai puncak 5,33%. Tapi perhatikan area di sebelah kanan garis putus-putus, yaitu periode data Test Oktober 2025 sampai akhir 2026: walaupun The Fed sempat memangkas suku bunga ke sekitar 3,88%, yield obligasi AS 10 tahun tetap tinggi di kisaran 5% dan Rupiah malah menembus rekor baru sampai Rp18.427. Untuk analisis korelasi dan uji statistiknya akan dilanjutkan oleh Rizqi."*

---

### SLIDE 4 — Korelasi Pearson: Tren Level vs Perubahan Harian ($\Delta$)
**Pembicara:** Rizqi Bagas Wicaksono (`20240801187`)

* **a) Poin Siap Salin ke PPT/Canva:**
  * **Heatmap Kiri (Data Level Mentah):** `USD_IDR` tampak berkorelasi tinggi dengan `US10Y` (**+0,82**) dan `Fed_Rate` (**+0,57**), namun sesama variabel $X$ juga saling berkorelasi kuat (`Fed_Rate` vs `US10Y` = **+0,88**).
  * **Hati-hati Jebakan Tren:** Korelasi tinggi pada data *level* yang sama-sama naik belum tentu kausalitas murni (rawan *korelasi semu*).
  * **Heatmap Kanan (Perubahan Harian Stasioner $\Delta$, AS $t-1 \to$ RI $t$):** Perubahan harian Rupiah paling erat berkorelasi positif dengan **`DXY` (+0,37)** dan **`US10Y` (+0,18)**.
  * **Kenapa `Fed_Rate` harian kecil (+0,04)?** Karena suku bunga The Fed bersifat *step-function* (hanya berubah saat rapat FOMC ~8 kali setahun).
* **b) Visual / Tabel yang Ditempel:**
  * Gambar: `scraping_data/hasil_olah/02_heatmap_korelasi.png`
* **c) Skrip Bicara ("Cara Ngomong" — Rizqi):**
  > *"Terima kasih Fadhil. Sekarang kita masuk ke Korelasi Pearson. Kami sengaja tampilkan dua heatmap berdampingan. Di sebelah kiri, kalau pakai angka level mentah, kelihatannya US10Y korelasinya gede banget 0,82 ke Rupiah. Tapi kita harus hati-hati, karena data yang sama-sama punya tren naik bisa menghasilkan korelasi semu. Begitu kita lihat heatmap kanan — yaitu perubahan harian yang sudah bersih dari tren dan disesuaikan zona waktu pasar AS semalam — kelihatan penggerak harian Rupiah yang paling kuat adalah perubahan Indeks Dolar DXY sebesar +0,37 dan yield US10Y sebesar +0,18. Semua tandanya positif, artinya Dolar dan yield AS naik, Rupiah melemah."*

---

### SLIDE 5 — Uji Stasioneritas (ADF) & 4 Uji Asumsi Klasik OLS
**Pembicara:** Rizqi Bagas Wicaksono (`20240801187`)

* **a) Poin Siap Salin ke PPT/Canva:**
  * **Uji Stasioneritas ADF:** Data *Level* **Tidak Stasioner** ($p > 0,22$) $\rightarrow$ OLS Level gugur sebagai dasar kesimpulan; Data *First Difference* ($\Delta$) **100% Stasioner** ($p = 0,0000$) $\rightarrow$ **Model 2 ($\Delta$) dipakai sebagai Model Utama**.
  * **Multikolinearitas (VIF):** Semua variabel pada Model 2 memiliki **VIF `1,00` – `1,15` (< 10)** $\rightarrow$ **Lolos** sempurna.
  * **Heteroskedastisitas (Breusch-Pagan):** Pada Model 2 nilai **$p = 0,1656$ (> 0,05)** $\rightarrow$ **Lolos** (varians residual konstan/homoskedastis).
  * **Autokorelasi & Normalitas:** DW membaik dari `0,071` ke **`2,467`**, namun uji **Breusch-Godfrey masih $p = 0,0000 < 0,05$**, sehingga **autokorelasi sisa ditangani dengan standard error robust HAC (Newey-West)**; ukuran sampel besar ($N=1.548$) menjamin konsistensi OLS (*Central Limit Theorem*).
* **b) Visual / Tabel yang Ditempel:**
  * Gambar: `scraping_data/hasil_olah/05_diagnostik_asumsi_klasik.png`
  * Referensi angka: `scraping_data/hasil_olah/uji_stasioneritas_adf.csv`, `vif.csv`, dan `ringkasan_asumsi_klasik.csv`
* **c) Skrip Bicara ("Cara Ngomong" — Rizqi):**
  > *"Sebelum baca regresi OLS, wajib lolos uji stasioneritas dan asumsi klasik dulu. Dari uji ADF, semua data level mentah ternyata tidak stasioner, jadi kalau dipaksa regresi bakal kena spurious regression atau regresi lancung. Karena itu kami mentransformasi data ke First Difference atau selisih perubahan harian sebagai Model Utama. Di Model First Difference ini: semua variabel sudah stasioner, VIF-nya cuma 1,0 sampai 1,15 alias bebas multikolinearitas, dan uji Breusch-Pagan p-value-nya 0,1656 di atas 0,05 yang berarti lolos heteroskedastisitas. Untuk autokorelasi, Durbin-Watson memang membaik drastis dari 0,07 ke 2,47, tapi karena uji Breusch-Godfrey p-value-nya masih di bawah 0,05, masih ada autokorelasi sisa yang kami tangani secara resmi menggunakan standard error robust Newey-West atau HAC."*

---

### SLIDE 6 — Hasil Uji Hipotesis Utama (Model 2: OLS First Difference + HAC)
**Pembicara:** Rizqi Bagas Wicaksono (`20240801187`)

* **a) Poin Siap Salin ke PPT/Canva:**
  * **Persamaan Model Utama (Stasioner):** $\Delta \text{USD\_IDR}_t = 2,05 + 30,10\,\Delta\text{Fed\_Rate}_{t-1} + 56,70\,\Delta\text{DXY}_{t-1} + 71,91\,\Delta\text{US10Y}_{t-1}$
  * **Uji F Simultan:** **$p = 0,0000$ (< 0,05)** dengan **$R^2 = 13,80\%$** $\rightarrow$ Ketiga indikator AS secara bersama-sama signifikan memengaruhi perubahan harian kurs Rupiah.
  * **`DXY` Signifikan ($p = 0,0000$, $z = 11,87$):** Kenaikan DXY **1 poin** semalam melemahkan Rupiah keesokan harinya sebesar **+Rp56,70**.
  * **`US10Y` Signifikan ($p = 0,0249$, $z = 2,24$):** Kenaikan *yield* AS **1% (100 bps)** melemahkan Rupiah sebesar **+Rp71,91**.
  * **`Fed_Rate` Tidak Signifikan Langsung ($p = 0,5386$, $\beta = +30,10$):** Arah positif sesuai teori, namun efek hariannya sudah diserap lebih dulu (*priced-in*) oleh pasar lewat `US10Y` dan `DXY`.
* **b) Visual / Tabel yang Ditempel:**
  * Tabel baris `Model_2_FirstDiff_HAC` dari `scraping_data/hasil_olah/ringkasan_uji_hipotesis.csv`
* **c) Skrip Bicara ("Cara Ngomong" — Rizqi):**
  > *"Dari hasil uji asumsi tadi, kami menjadikan Model 2 First Difference dengan HAC sebagai dasar kesimpulan utama penelitian, bukan OLS Level. Hasilnya sekarang 100% selaras dengan teori ekonomi: Uji F simultan signifikan dengan p-value 0,0000 dan R-squared perubahan harian 13,8% — yang di data return valas harian sudah tergolong kuat. Secara parsial, DXY berpengaruh positif paling signifikan: tiap indeks Dolar naik 1 poin semalam, besoknya Rupiah melemah sekitar 56,7 Rupiah. Yield obligasi AS 10 tahun juga signifikan positif dengan p-value 0,0249, melemahkan Rupiah hampir 72 Rupiah tiap naik 1 persen. Sedangkan Fed Rate tidak signifikan secara langsung di fluktuasi harian karena pasar obligasi dan valas sudah mengantisipasi pengumuman The Fed lewat pergerakan US10Y dan DXY. Selanjutnya perbandingan prediksi dengan XGBoost akan dijelaskan Zefhana."*

---

### SLIDE 7 — Evaluasi Prediksi Awal: Kenapa Model Statis Gagal ($R^2$ Minus)?
**Pembicara:** Zefhana Ananda (`20240801047`)

* **a) Poin Siap Salin ke PPT/Canva:**
  * **Skema Uji Prediksi:** 80% Data Latih (*Train*: Jan 2021 – Okt 2025, 1.240 hari) vs 20% Data Uji (*Test*: Okt 2025 – Des 2026, 310 hari).
  * **Hasil Model Statis ($Y_t = f(X_t)$ tanpa konteks waktu):**
    * OLS Statis: **RMSE Rp1.105,00** | **$R^2 = -2,4023$**
    * XGBoost Statis: **RMSE Rp1.673,24** | **$R^2 = -6,8011$**
  * **Penyebab Utama:** Pohon keputusan **XGBoost tidak bisa ekstrapolasi** di atas rekor tertinggi data *Train* (**Rp17.052**), padahal kurs aktual 2026 tembus **Rp18.427**.
* **b) Visual / Tabel yang Ditempel:**
  * Gambar: **Panel A (atas)** dari `scraping_data/hasil_olah/03_prediksi_vs_aktual.png`
* **c) Skrip Bicara ("Cara Ngomong" — Zefhana):**
  > *"Terima kasih Rizqi. Masuk ke tahap prediksi, kami membagi data 80% awal sebagai data latihan dan 20% terbaru — Oktober 2025 sampai Desember 2026 — sebagai data ujian. Di percobaan pertama, kalau kita menebak level kurs mentah-mentah tanpa informasi deret waktu, hasilnya meleset jauh dan R-squared-nya minus, bahkan XGBoost kalah parah dari OLS. Kenapa? Lihat garis titik-titik merah di Panel A: rekor kurs tertinggi selama masa latihan cuma Rp17.052. Karena algoritma berbasis pohon seperti XGBoost cuma merata-ratakan angka yang pernah dilihat waktu latihan, dia mustahil menebak angka Rp18.000 ke atas. Apalagi bunga The Fed di 2026 mirip tahun 2022, jadi XGBoost mengira kurs masih di Rp15.800-an."*

---

### SLIDE 8 — Model Time-Series ($\Delta$ + Lag) vs Pembanding *"Kurs Kemarin"*
**Pembicara:** Zefhana Ananda (`20240801047`)

* **a) Poin Siap Salin ke PPT/Canva:**
  * **Solusi Time-Series:** Model memprediksi perubahan harian $\Delta Y_t$, lalu direkonstruksi ke Rupiah ($\hat{Y}_t = Y_{t-1} + \widehat{\Delta Y}_t$).
  * **Wajib Diadu dengan *Baseline Naif (Kurs Kemarin)*:** Menebak *"kurs hari ini = kurs kemarin"* saja sudah memberi **$R^2 = 0,9858$**, **MAPE 0,27%**, dan **RMSE Rp71,41**!
  * **Bukti Nilai Tambah Riil ($R^2_\Delta$ pada Perubahan Harian):**
    * *Baseline Kurs Kemarin:* RMSE **Rp71,41** | $R^2_\Delta = \mathbf{-0,0070}$ (~0%)
    * **OLS Dinamis ($\Delta$+Lag):** RMSE **Rp67,53** | MAPE **0,26%** | $R^2 = 0,9873$ | **$R^2_\Delta = \mathbf{9,96\%}$**
    * **XGBoost Dinamis ($\Delta$+Lag):** RMSE **Rp66,62** | MAPE **0,25%** | $R^2 = 0,9876$ | **$R^2_\Delta = \mathbf{12,38\%}$** *(Terbaik!)*
* **b) Visual / Tabel yang Ditempel:**
  * Gambar: **Panel B (bawah)** dari `scraping_data/hasil_olah/03_prediksi_vs_aktual.png`
  * Tabel lengkap: `scraping_data/hasil_olah/perbandingan_model.csv`
* **c) Skrip Bicara ("Cara Ngomong" — Zefhana):**
  > *"Supaya XGBoost tidak mentok ekstrapolasi, kami ubah target prediksinya menjadi perubahan kurs harian yang stasioner ditambah fitur lag, baru ditambahkan ke kurs kemarin. Hasilnya RMSE turun drastis ke Rp66,6 dan R-squared level mencapai 0,9876. TAPI di sini kami ingin jujur secara statistik: angka R-squared 0,987 itu sebagian besar memang bawaan posisi kurs kemarin — karena kalau kita tebak 'kurs hari ini sama persis dengan kurs kemarin' saja, R-squared-nya sudah 0,9858 dengan RMSE Rp71,41. Nah, untuk membuktikan apakah model kami beneran pintar atau cuma nebeng kurs kemarin, kami hitung R-squared Delta khusus pada perubahan hariannya. Di situ tebakan kurs kemarin nilainya nol persen, sedangkan OLS Dinamis mampu menjelaskan 10% perubahan harian dengan RMSE turun ke Rp67,53, dan XGBoost Dinamis jadi pemenang dengan menjelaskan 12,4% perubahan harian dan menurunkan RMSE ke Rp66,62."*

---

### SLIDE 9 — Feature Importance XGBoost
**Pembicara:** Zefhana Ananda (`20240801047`)

* **a) Poin Siap Salin ke PPT/Canva:**
  * **Peringkat 1 — `d_DXY_lag1` (`31,79%`):** Perubahan Indeks Dolar AS sesi pasar sebelumnya mendominasi hampir sepertiga bobot keputusan XGBoost.
  * **Peringkat 2 — `d_USD_IDR_lag1` (`14,79%`):** Efek koreksi/momentum perubahan kurs Rupiah hari sebelumnya.
  * **Peringkat 3 s.d. 5 (`~9,7%`–`9,9%`):** `Fed_Rate_lag1` (`9,91%`), `d_DXY` (`9,69%`), dan `d_US10Y_lag1` (`9,69%`).
  * **Validasi Silang Metode:** Temuan fitur terpenting XGBoost (`d_DXY_lag1`) **konsisten 100%** dengan variabel paling signifikan pada Uji t Model 2 OLS!
* **b) Visual / Tabel yang Ditempel:**
  * Gambar: `scraping_data/hasil_olah/04_feature_importance.png`
* **c) Skrip Bicara ("Cara Ngomong" — Zefhana):**
  > *"Kalau kita bongkar isi otak XGBoost lewat grafik Feature Importance di panel kanan, ternyata fitur yang paling menentukan prediksi perubahan kurs Rupiah adalah d_DXY_lag1 — yaitu perubahan indeks Dolar AS sesi semalam — dengan bobot hampir 32%, disusul momentum kurs kemarin sekitar 15%, lalu level suku bunga Fed dan perubahan yield US10Y. Menariknya, lebih dari 74% bobot keputusan XGBoost bertumpu pada fitur lag hari-hari sebelumnya, dan juara satunya sama persis dengan hasil Uji t di regresi OLS tadi, yaitu DXY."*

---

### SLIDE 10 — Kesimpulan Akhir
**Pembicara:** Zefhana Ananda (`20240801047`)

* **a) Poin Siap Salin ke PPT/Canva:**
  * **1. Dasar Metodologi yang Valid:** Karena data *level* tidak stasioner, kesimpulan pengaruh wajib didasarkan pada **Model 2 (OLS *First Difference* + Robust HAC)** yang stasioner, bebas multikolinearitas, dan homoskedastis.
  * **2. Pengaruh Indikator Makro AS:** Secara simultan signifikan ($p < 0,001$, $R^2 = 13,80\%$); secara parsial kenaikan **`DXY` (+Rp56,70/poin)** dan **`US10Y` (+Rp71,91/%)** signifikan melemahkan Rupiah, sedangkan efek harian `Fed_Rate` bersifat tidak langsung melalui pasar obligasi & valas.
  * **3. Komparasi OLS vs XGBoost:** XGBoost gagal pada data level non-stasioner karena batas ekstrapolasi, tetapi pada data stasioner ($\Delta + \text{Lag}$) **XGBoost menjadi model terbaik** (RMSE **Rp66,62**, MAPE **0,25%**, $R^2_\Delta = \mathbf{12,38\%}$), mengungguli OLS (RMSE **Rp67,53**) maupun *Baseline Kurs Kemarin* (RMSE **Rp71,41**).
* **b) Visual / Tabel yang Ditempel:**
  * Ringkasan 2 kotak (*Box 1: Kesimpulan Inferensi OLS Model 2* | *Box 2: Kesimpulan Prediksi XGBoost vs OLS vs Kurs Kemarin*).
* **c) Skrip Bicara ("Cara Ngomong" — Zefhana):**
  > *"Sebagai penutup, ada tiga kesimpulan utama kelompok kami. Pertama, secara metodologi statistik, regresi pada data kurs wajib distasionerkan dulu ke First Difference dan dikoreksi dengan HAC agar kesimpulannya tidak bias. Kedua, dari Model 2 tersebut terbukti bahwa penguatan indeks Dolar DXY dan kenaikan yield obligasi AS 10 tahun berpengaruh positif dan signifikan melemahkan Rupiah, sementara suku bunga The Fed bekerja secara tidak langsung lewat ekspektasi pasar. Ketiga, untuk prediksi, setelah masalah gagal ekstrapolasi diatasi lewat differencing, baik OLS maupun XGBoost terbukti mampu mengalahkan tebakan naif kurs kemarin, dengan XGBoost unggul tipis sebagai model paling akurat. Sekian presentasi dari Kelompok 8, terima kasih, kami persilakan jika ada pertanyaan."*

---

## BAGIAN 2: KAMUS ANGKA "BAHASA MANUSIA"
*(Pegangan wajib buat bertiga biar paham luar-dalam semua angka di tabel tanpa bingung istilah rumit)*

1. **Uji ADF (`p > 0,22` di Level vs `p = 0,0000` di First Difference):**
   * *Artinya:* Cek apakah datanya "jalan terus naik/turun tanpa patokan rata-rata tetap" atau "stabil bolak-balik di sekitar angka nol". Kalau `p < 0,05` berarti **Stasioner (stabil & aman diregresi)**. Data mentah kita `p > 0,22` (nggak stabil), makanya kita ambil **selisih perubahan hariannya ($\Delta$)** yang `p = 0,0000` (stabil 100%).
2. **VIF (`1,003` – `1,150` di Model 2; `1,888` – `4,778` di Model 1):**
   * *Artinya:* Cek apakah sesama variabel penjelas ($X_1, X_2, X_3$) "kembar/tumpang tindih". Batas bahayanya `> 10` (waspada `> 5`). Angka `1,00 – 1,15` di Model 2 artinya **ketiga variabel perubahan harian hampir tidak tumpang tindih sama sekali (aman total)**.
3. **Uji Breusch-Pagan (`p = 0,1656` di Model 2 vs `p = 0,0000` di Model 1):**
   * *Artinya:* Cek apakah tebakan melesetnya (error/residual) makin lama makin melebar atau stabil merata. Di uji ini kita justru **mengincar `p > 0,05` (Homoskedastis = error stabil)**. Model 2 punya `p = 0,1656 > 0,05` $\rightarrow$ **Lolos!**
4. **Durbin-Watson (`2,467` di Model 2 vs `0,071` di Model 1) & Breusch-Godfrey (`p = 0,0000`) + HAC:**
   * *Artinya:* Cek apakah error hari ini masih "nyangkut/nular" dari error hari-hari kemarin (*autokorelasi*). Angka DW idealnya `2,0`. Di Model 1 angkanya `0,071` (parah banget karena tren). Di Model 2 angkanya `2,467` (penyakit trennya sembuh), **tapi** waktu dicek lebih teliti sampai 5 hari ke belakang pakai uji **Breusch-Godfrey**, `p-value`-nya masih `0,0000` (< 0,05), artinya masih ada sisa pantulan harian. Solusi resminya: pakai **HAC (Newey-West)**, yaitu pengaman yang otomatis menyesuaikan *standard error* supaya *p-value* Uji t kita tetap akurat walau ada sisa autokorelasi.
5. **Uji F (`p = 0,0000`) dan Uji t/z Model 2 (`DXY p = 0,0000`, `US10Y p = 0,0249`, `Fed_Rate p = 0,5386`):**
   * *Artinya:* Uji F mengecek **"kalau bertiga bareng-bareng ngaruh nggak?"** (`p = 0,0000 < 0,05` = ngaruh banget!). Uji t/z mengecek **"masing-masing sendirian ngaruh nggak?"**: `DXY` (`+56,70`) dan `US10Y` (`+71,91`) punya `p < 0,05` (positif & signifikan melemahkan Rupiah), sedangkan `Fed_Rate` `p = 0,5386` (>= 0,05, efek langsung hariannya nggak signifikan karena sudah diwakili pergerakan obligasi & Dolar).
6. **$R^2$ Model 2 = `0,1380` (13,80%):**
   * *Artinya:* **13,8% naik-turunnya perubahan kurs Rupiah dari hari ke hari** bisa dijelaskan oleh perubahan semalam di `DXY`, `US10Y`, dan `Fed_Rate` (sisanya 86,2% dipengaruhi faktor domestik RI seperti intervensi Bank Indonesia, BI Rate, arus modal lokal, dan sentimen global lain). Di data perubahan harga harian pasar keuangan, angka 13,8% itu sudah tergolong tinggi dan jujur!
7. **Kenapa $R^2$ Model Statis Bisa Minus (`-2,4023` di OLS & `-6,8011` di XGBoost)?**
   * *Artinya:* $R^2$ membandingkan tebakan model kita dengan tebakan super bodoh *"tebak saja nilai rata-rata data Test terus tiap hari"*. Kalau $R^2$ **minus**, artinya tebakan model kita **lebih meleset daripada sekadar menebak rata-rata data Test** — gara-gara kurs 2026 naik ke Rp18.000+ tapi model statis masih menebak di Rp15.800–Rp16.400.
8. **Baseline Kurs Kemarin (`RMSE Rp71,41`, `R² 0,9858`, `R²_Δ -0,0070`) vs OLS Dinamis (`RMSE Rp67,53`, `R²_Δ 9,96%`) vs XGBoost Dinamis (`RMSE Rp66,62`, `R²_Δ 12,38%`):**
   * *Artinya:*
     * **RMSE (Rp):** Rata-rata melesetnya dalam Rupiah (makin kecil makin jago: Rp71,41 $\to$ turun ke Rp67,53 di OLS $\to$ turun lagi ke **Rp66,62** di XGBoost).
     * **MAPE (%):** Rata-rata persentase melesetnya (cuma meleset **0,25%** dari harga kurs aktual!).
     * **$R^2$ Level (`0,9858` vs `0,9876`):** Kelihatan hampir 99% karena kurs hari ini memang 98,6% mirip kurs kemarin.
     * **$R^2_\Delta$ (`~0%` vs `10,0%` vs `12,4%`):** Pengukur kejujuran yang paling adil — murni menilai seberapa jago model menebak **selisih naik/turunnya kurs besok dibanding hari ini**. Kurs kemarin nilainya 0%, OLS 10,0%, dan XGBoost menang di 12,4%!

---

## BAGIAN 3: Q&A PERTANYAAN JEBAKAN DOSEN (JAWABAN SINGKAT 2–3 KALIMAT)

1. **Dosen: *"Pada Model Dinamis (OLS & XGBoost Time-Series), apakah fitur makronya murni memakai lag $t-1$ (forecasting murni) atau ikut memakai perubahan hari-$t$ (nowcasting)?"***
   * **Jawaban Jujur:** *"Pada spesifikasi Model Dinamis prediktif kami, fiturnya menggabungkan *lag* historis ($t-1, t-2$) sekaligus perubahan makro pada tanggal $t$ (`d_DXY`, `d_US10Y`, `d_Fed_Rate`), sehingga secara ketat bersifat **estimasi bersyarat / nowcasting** (memprediksi kurs hari-$t$ dengan skenario kondisi makro AS hari-$t$ diketahui). Namun dari *Feature Importance* XGBoost terbukti lebih dari **74% bobot prediksi tetap berasal dari fitur masa lalu ($t-1$ dan $t-2$)**, terutama `d_DXY_lag1` sebesar 31,8%."*

2. **Dosen: *"Kenapa kesimpulan utamanya pakai Model 2 ($R^2 = 13,8\%$) dan bukan Model 1 OLS Level yang $R^2$-nya 85,8%?"***
   * **Jawaban:** *"Karena dari Uji ADF seluruh data Level tidak stasioner ($p > 0,22$), sehingga $R^2 = 85,8\%$ pada OLS Level adalah regresi lancung (*spurious regression*) yang membuat tanda koefisien `Fed_Rate` dan `DXY` terbalik negatif. Sesuai kaidah ekonometrika, kesimpulan kausal wajib diambil dari Model 2 (*First Difference*) yang sudah stasioner, homoskedastis, dan seluruh tanda koefisiennya positif sesuai teori ekonomi."*

3. **Dosen: *"Di tabel asumsi klasik Model 2, Durbin-Watson sudah 2,467 tapi kenapa Breusch-Godfrey masih $p = 0,0000$?"***
   * **Jawaban:** *"Transformasi *first difference* sudah menghilangkan autokorelasi positif berat akibat tren (DW naik dari `0,071` ke `2,467`), tetapi uji Breusch-Godfrey hingga lag ke-5 mendeteksi masih adanya autokorelasi sisa jangka pendek. Oleh sebab itu, seluruh pengujian hipotesis pada Model 2 kami koreksi menggunakan **standard error robust Newey-West (HAC)** agar *p-value* Uji t tetap valid dan tidak bias."*

4. **Dosen: *"Angka $R^2 = 0,9876$ pada prediksi XGBoost tinggi sekali, bukannya itu cuma efek kurs kemarin?"***
   * **Jawaban:** *"Betul sekali Pak/Bu, karena itu kami sengaja menampilkan baris pembanding **Baseline Naif (Kurs Kemarin)** yang memang sudah menghasilkan $R^2 = 0,9858$ dan RMSE Rp71,41. Namun ketika diukur pada kemampuan menebak perubahan hariannya ($R^2_\Delta$), tebakan kurs kemarin bernilai ~0%, sedangkan OLS Dinamis mencapai $R^2_\Delta = 10,0\%$ (RMSE Rp67,53) dan XGBoost mencapai $R^2_\Delta = 12,4\%$ (RMSE Rp66,62), membuktikan adanya peningkatan akurasi nyata di atas *random walk*."*

5. **Dosen: *"Kenapa `Fed_Rate` tidak signifikan secara harian di Model 2? Berarti kebijakan The Fed tidak memengaruhi Rupiah?"***
   * **Jawaban:** *"Tetap memengaruhi secara tidak langsung, Pak/Bu. Suku bunga The Fed hanya berubah beberapa kali setahun saat rapat FOMC, sementara ekspektasi pasar terhadap keputusan The Fed sudah diperdagangkan setiap hari lebih dulu melalui pergerakan *yield* obligasi `US10Y` dan indeks Dolar `DXY` yang terbukti signifikan."*

6. **Dosen: *"Jadi lebih bagus mana, Regresi Linear Berganda (OLS) atau XGBoost?"***
   * **Jawaban:** *"Keduanya unggul di fungsi yang berbeda: **OLS** jauh lebih unggul untuk **uji hipotesis dan interpretasi ekonomi** karena menghasilkan besaran koefisien Rupiah dan *p-value*, sedangkan **XGBoost** lebih unggul untuk **akurasi prediksi pada data yang sudah stasioner** (RMSE terendah Rp66,62 dan $R^2_\Delta$ tertinggi 12,38%) tetapi tidak boleh dipakai langsung pada data tren non-stasioner karena tidak bisa ekstrapolasi."*
