# Panduan Slide, Bedah Visual Grafik & Skrip Presentasi UAS Statistik — Kelompok 8

**Judul Penelitian:**
*Analisis Pengaruh Kebijakan Suku Bunga The Fed, Indeks Dolar AS (DXY), dan Yield Obligasi AS 10 Tahun terhadap Nilai Tukar USD/IDR Periode 2021–2026 Menggunakan Regresi Linear Berganda dan XGBoost*

**Pembagian Porsi Presentasi (Rata 3 Anggota):**
1. **Fadhil Afiq Badruzzaman (`20240801119`)** $\rightarrow$ **Slide 1 – Slide 3** *(Pembuka, Profesi & Ketertarikan, Lingkup/Kriteria Data & Arti Yield 10 Tahun, Statistik Deskriptif & Bedah Grafik Tren 4 Variabel)*
2. **Rizqi Bagas Wicaksono (`20240801187`)** $\rightarrow$ **Slide 4 – Slide 6** *(Bedah Gambar Heatmap Korelasi, Bedah 4 Panel Grafik Uji Asumsi Klasik + HAC, Hasil Tabel Uji Hipotesis Model 2)*
3. **Zefhana Ananda (`20240801047`)** $\rightarrow$ **Slide 7 – Slide 10** *(Bedah Grafik Gagalnya Model Statis, Bedah Grafik Adu Prediksi vs Kurs Kemarin, Bedah Grafik Feature Importance XGBoost, Kesimpulan Akhir)*

---

## Daftar Cepat: Gambar Mana Masuk ke Slide Berapa?

| Nama File Gambar / Tabel di `output/` | Dipasang di Slide | Siapa yang Menjelaskan | Inti Cerita Gambarnya |
| :--- | :---: | :---: | :--- |
| Tabel `00_statistik_deskriptif.csv` + Gambar **`01_tren_4_variabel.png`** | **Slide 3** | **Fadhil** | Pergerakan 4 variabel 2021–2026 & kenapa di 2026 bunga Fed turun tapi Rupiah tetap tembus Rp18.400. |
| Gambar **`02_heatmap_korelasi.png`** *(Kiri vs Kanan)* | **Slide 4** | **Rizqi** | Bedanya korelasi tren jangka panjang (Level) vs reaksi murni harian yang sudah stasioner ($\Delta$). |
| Gambar **`05_diagnostik_asumsi_klasik.png`** *(4 Panel)* | **Slide 5** | **Rizqi** | Bukti visual kenapa OLS Level kena autokorelasi parah & kenapa Model 2 ($\Delta$) lolos asumsi klasik. |
| Tabel **`ringkasan_uji_hipotesis.csv`** *(Model 2)* | **Slide 6** | **Rizqi** | Bukti `DXY` (+Rp56,70) & `US10Y` (+Rp71,91) signifikan melemahkan Rupiah, sedangkan `Fed_Rate` efeknya tidak langsung. |
| Gambar **`03_prediksi_vs_aktual.png` (Fokus Panel A - Atas)** | **Slide 7** | **Zefhana** | Kenapa garis prediksi XGBoost Statis nyungsep di bawah garis batas merah Rp17.052 ($R^2$ minus). |
| Gambar **`03_prediksi_vs_aktual.png` (Fokus Panel B - Bawah)** + Tabel **`perbandingan_model.csv`** | **Slide 8** | **Zefhana** | Adu kejujuran model Time-Series vs *Baseline Kurs Kemarin* ($R^2$ Level vs $R^2_\Delta$). |
| Gambar **`04_feature_importance.png`** *(Kiri vs Kanan)* | **Slide 9** | **Zefhana** | Kenapa di model statis XGBoost tertipu `Fed_Rate`, tapi di model dinamis kompak memilih `d_DXY_lag1` (31,8%). |

---

## BAGIAN 1: SUSUNAN 10 SLIDE + BEDAH GAMBAR ("KENAPA BENTUKNYA GINI-GITU?")

---

### SLIDE 1 — Bidang Profesi, Masalah, Tujuan & Tata Cara Pengolahan Data
**Pembicara:** Fadhil Afiq Badruzzaman (`20240801119`)

* **a) Poin Siap Salin ke PPT/Canva:**
  * **Bidang Profesi & Alasan Ketertarikan:** *Financial Data Analyst* & *FX Risk Analyst* — pergerakan `USD/IDR` berdampak langsung pada biaya impor, infrastruktur IT/*cloud*, dan risiko bisnis.
  * **Masalah & Tujuan Penyelesaian:** Meneliti pelemahan Rupiah 2021–2026 untuk **(1)** menguji pengaruh suku bunga The Fed, DXY, & Yield AS 10Y serta **(2)** memprediksi pergerakan kurs.
  * **Tata Cara Pengolahan Data yang Direncanakan:**
    `Web Scraping Python` $\to$ `Data Cleaning Sesuai Kriteria` $\to$ `Korelasi & Uji Asumsi Klasik` $\to$ `Uji Hipotesa Regresi OLS & Algoritma XGBoost` $\to$ `Penarikan Kesimpulan`.
* **b) Visual di Slide:** Halaman judul Kelompok 8 + bagan panah 5 langkah *Tata Cara Pengolahan Data* di atas.
* **c) Skrip Bicara ("Cara Ngomong" — Fadhil):**
  > *"Selamat pagi/siang Bapak/Ibu Dosen dan teman-teman, kami dari Kelompok 8 bersama saya Fadhil, lalu Rizqi dan Zefhana. Sesuai tahapan proyek UAS, pertama kami menetapkan bidang profesi yaitu **Financial Data Analyst dan FX Risk Analyst**. Kami tertarik di bidang ini karena gejolak kurs Dolar ke Rupiah berdampak langsung ke biaya impor bahan baku sampai harga sewa server cloud IT. Masalah yang kami teliti adalah fluktuasi USD/IDR sepanjang 2021–2026, dengan tujuan mengukur pengaruh kebijakan moneter AS sekaligus memprediksi arah nilai tukar. Tata cara pengolahan data yang kami rencanakan dimulai dari web scraping dengan Python, data cleaning sesuai kriteria, analisis korelasi dan uji asumsi klasik, pengujian hipotesa regresi linear berganda, hingga perbandingan prediksi menggunakan algoritma khusus XGBoost."*

---

### SLIDE 2 — Lingkup, Kriteria Data, Web Scraping Python & Data Cleaning
**Pembicara:** Fadhil Afiq Badruzzaman (`20240801119`)

* **a) Poin Siap Salin ke PPT/Canva:**
  * **Lingkup Data (6 Tahun):** Deret waktu harian **4 Januari 2021 – 18 Desember 2026** (**$N = 1.550$ hari kerja**). *(Catatan `US10Y`: "10 Tahun" adalah tenor surat utang patokan global yang diperdagangkan & berubah nilainya setiap hari)*.
  * **Kriteria Data & Web Scraping Manual Python (`src/scrape_clean.py`):** Data numerik harian resmi, ditarik dengan *web scraping* manual menggunakan `requests` + `BeautifulSoup` (ekstraksi metadata HTML & CSV dari **FRED**) dan `requests` + parsing JSON manual (dari *endpoint* grafik **Yahoo Finance**):
    * **FRED `DFF`:** `https://fred.stlouisfed.org/series/DFF` & `https://fred.stlouisfed.org/graph/fredgraph.csv?id=DFF`
    * **FRED `DGS10`:** `https://fred.stlouisfed.org/series/DGS10` & `https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS10`
    * **Yahoo Finance `DX-Y.NYB`:** `https://query1.finance.yahoo.com/v8/finance/chart/DX-Y.NYB`
    * **Yahoo Finance `USDIDR=X`:** `https://query1.finance.yahoo.com/v8/finance/chart/USDIDR=X`
  * **Data Cleaning Sesuai Kriteria (*Before $\to$ After*):** Penyatuan kalender hari kerja (*forward-fill* libur), hapus nilai kosong, koreksi **18 titik *bad-tick/glitch*** (>1,7% dari median 31 hari) $\to$ menghasilkan **1.550 baris bersih (0 *missing value*)**.
  * **Penyesuaian Zona Waktu:** Pasar Rupiah tutup sore sebelum pasar AS buka malamnya $\to$ perubahan Rupiah hari-$t$ ($\Delta \text{USD/IDR}_t$) dipasangkan dengan perubahan pasar AS sesi semalam ($\Delta X_{t-1}$).
* **b) Visual di Slide:** Tabel Bukti *Before vs After Data Cleaning* + contoh baris `dataset_final_clean.xlsx`:

| File Data | Tahap | Jumlah Baris | Keterangan Hasil Scraping & Cleaning Python |
| :--- | :---: | :---: | :--- |
| [`fed_rate_raw.csv`](../data/raw/fed_rate_raw.csv) | Mentah (*Scraping* FRED: `requests` + `BeautifulSoup`) | 2.178 baris | Termasuk Sabtu–Minggu |
| [`us10y_raw.csv`](../data/raw/us10y_raw.csv) | Mentah (*Scraping* FRED: `requests` + `BeautifulSoup`) | 1.555 baris | Ada baris kosong di hari libur obligasi AS |
| [`dxy_raw.csv`](../data/raw/dxy_raw.csv) | Mentah (*Scraping* Yahoo: `requests` JSON manual) | 1.500 baris | Hari bursa berjangka AS |
| [`usdidr_raw.csv`](../data/raw/usdidr_raw.csv) | Mentah (*Scraping* Yahoo: `requests` JSON manual) | 1.551 baris | Ada 18 titik *bad-tick/glitch* kuotasi |
| **[`dataset_final_clean.csv`](../data/processed/dataset_final_clean.csv)** | **Final (*Data Cleaning*)** | **1.550 baris** | **Seragam, 0 *missing value*, 18 *glitch* bersih** |

* **c) Skrip Bicara ("Cara Ngomong" — Fadhil):**
  > *"Masuk ke Slide 2 tentang lingkup, kriteria, scraping, dan cleaning data. Lingkup data kami adalah data harian 6 tahun dari Januari 2021 sampai Desember 2026. Sekilas info soal variabel US10Y: angka '10 Tahun' itu adalah jenis tenor surat utang pemerintah AS yang jadi patokan investor global, dan yield-nya bergerak setiap hari kerja sehingga bisa diteliti harian selama 6 tahun. Untuk pencarian data, kami melakukan web scraping manual memakai Python — menggunakan library requests dan BeautifulSoup untuk mengambil metadata HTML sekaligus CSV dari situs FRED, serta requests dengan parsing JSON manual langsung ke endpoint grafik Yahoo Finance. Seperti terlihat di tabel, jumlah baris mentah awalnya beda-beda dari 1.500 sampai 2.178 baris dan masih ada data kosong serta 18 titik glitch lonjakan palsu. Setelah dilakukan data cleaning sesuai kriteria yang kami rencanakan, terbentuk dataset bersih 1.550 hari kerja tanpa nilai kosong, yang juga sudah disesuaikan perbedaan zona waktu pasar AS semalam terhadap pasar Rupiah hari ini."*

---

### SLIDE 3 — Statistik Deskriptif & Tren 4 Variabel (2021–2026)
**Pembicara:** Fadhil Afiq Badruzzaman (`20240801119`)

* **a) Poin Siap Salin ke PPT/Canva:**
  * **`USD_IDR`:** Rata-rata **Rp15.699,52** (Min **Rp13.828,14** di 2021 $\to$ Max **Rp18.427,90** di akhir 2026).
  * **`Fed_Rate`:** Rata-rata **3,31%** (Min **0,05%** $\to$ puncak **5,33%** $\to$ turun ke **3,88%–4,14%**).
  * **`DXY` & `US10Y`:** `DXY` rata-rata **100,87** (89,44 – 114,11); `US10Y` rata-rata **3,57%** (0,93% – 5,31%).
  * **Anomali Penting 2025–2026 (Kanan Garis Putus-putus):** Bunga The Fed turun dari puncaknya, tapi `US10Y` bertahan tinggi (~5%) dan Rupiah terus melemah menembus Rp18.000+.

* **b) Gambar & Tabel di Slide (`01_tren_4_variabel.png` + `00_statistik_deskriptif.csv`):**

![Pergerakan 4 Variabel Penelitian 2021-2026](../output/figures/01_tren_4_variabel.png)

* **d) Bedah Visual Gambar Ini — Kenapa Grafiknya Bentuknya Begini?**
  1. **Garis Biru (Kiri Atas — `USD/IDR`):** Miring menanjak terus dari kiri ke kanan (Rp13.800-an ke Rp18.400-an). Ingat: di grafik kurs, **garis naik = Rupiah melemah** (butuh lebih banyak Rupiah buat beli 1 Dolar).
  2. **Garis Merah (Kanan Atas — `Fed_Rate`):** Kenapa bentuknya **kayak anak tangga kotak-kotak**, beda sendiri dari grafik lain yang keriting? Karena suku bunga The Fed ditentukan lewat rapat resmi FOMC yang cuma diadakan sekitar **8 kali setahun**. Di luar hari rapat, angkanya datar. Tangganya naik curam di 2022–2023 karena AS waktu itu kena inflasi tinggi pasca-pandemi.
  3. **Garis Ungu (`DXY`) & Garis Hijau (`US10Y` — Bawah):** Keduanya bergerak tiap hari mengikuti jual-beli pasar global. Lonjakan paling curam terjadi di tahun 2022 bersamaan waktu The Fed agresif menaikkan bunga (`DXY` sempat tembus 114).
  4. **Garis Vertikal Putus-putus Hitam (`Batas Train/Test 2025-10`):** Ini pembatas 80% data latihan (kiri) dan 20% data ujian (kanan). Perhatikan di sebelah kanan garis itu: **tangga merah `Fed_Rate` sudah turun ke ~3,88%, TAPI garis hijau `US10Y` masih tinggi mendekati 5% dan garis biru `USD/IDR` malah naik makin tinggi ke Rp18.427!** *(Inilah petunjuk visual kenapa nanti model prediksi statis bakal ketipu kalau cuma patokan ke level bunga The Fed).*

* **c) Skrip Bicara ("Cara Ngomong" — Fadhil):**
  > *"Nah di Slide 3 ini kita bisa lihat pergerakan keempat variabel sekaligus. Garis biru kiri atas menunjukkan kurs Rupiah yang trennya melemah bertahap dari Rp13.828 di 2021 sampai Rp18.427 di akhir 2026. Kalau teman-teman lihat garis merah kanan atas, bentuknya seperti anak tangga karena suku bunga The Fed memang cuma berubah saat rapat FOMC beberapa kali setahun — naik tajam dari hampir 0% ke puncak 5,33% buat meredam inflasi AS. Yang paling menarik ada di sebelah kanan garis putus-putus hitam, yaitu periode data Test 2025–2026: walaupun tangga bunga The Fed sudah turun ke kisaran 3,88%, garis hijau yield obligasi AS 10 tahun ternyata bertahan tinggi di sekitar 5% dan Rupiah tetap melemah ke atas Rp18.000. Untuk bedah korelasi dan uji asumsinya akan dilanjutkan oleh Rizqi."*

---

### SLIDE 4 — Korelasi Pearson: Tren Level vs Perubahan Harian ($\Delta$)
**Pembicara:** Rizqi Bagas Wicaksono (`20240801187`)

* **a) Poin Siap Salin ke PPT/Canva:**
  * **Kotak Kiri (Data Level Mentah):** `USD_IDR` tampak berkorelasi tinggi dengan `US10Y` (**+0,82**) dan `Fed_Rate` (**+0,57**), serta sesama fitur `Fed_Rate`–`US10Y` sangat rapat (**+0,88**).
  * **Waspada Efek Tren:** Dua data yang sama-sama naik selama 6 tahun otomatis angkanya besar walaupun belum tentu hubungan harian langsung.
  * **Kotak Kanan (Perubahan Harian Stasioner $\Delta$, AS $t-1 \to$ RI $t$):** Mengukur reaksi murni harian; `USD_IDR` berkorelasi positif terkuat dengan **`DXY` (+0,37)** dan **`US10Y` (+0,18)**.
  * **Kenapa `Fed_Rate` jadi +0,04 di kanan?** Karena 95% hari kerja dalam setahun tangga `Fed_Rate` tidak berubah ($\Delta = 0$).

* **b) Gambar di Slide (`02_heatmap_korelasi.png`):**

![Heatmap Korelasi Pearson Level vs First Difference](../output/figures/02_heatmap_korelasi.png)

* **d) Bedah Visual Gambar Ini — Kenapa Warna Kiri & Kanan Beda Jauh?**
  1. **Cara baca warna:** Makin **merah pekat** mendekati `+1,00` artinya makin kompak bergerak searah; warna **abu-abu pucat** mendekati `0,00` artinya tidak bergerak barengan secara langsung.
  2. **Kenapa Kotak Kiri warnanya merah menyala semua (`0,82`, `0,88`, `0,67`)?** Karena Kotak Kiri menghitung angka *level* mentah. Selama 2021–2026, kurs Rupiah, bunga Fed, dan yield US10Y sama-sama naik dari bawah ke atas, jadi otomatis angkanya kelihatan besar semua — termasuk antara `Fed_Rate` dan `US10Y` (`0,88`) yang hampir kembar!
  3. **Kenapa Kotak Kanan warnanya jauh lebih kalem (`0,37`, `0,18`, `0,04`)?** Karena Kotak Kanan sudah membuang efek tren 6 tahun tadi dan cuma menanyakan: **"Kalau semalam di Amerika DXY atau US10Y naik, pagi ini Rupiah langsung ikut melemah nggak?"** Jawabannya kelihatan jujur: kotak `DXY` ke `USD_IDR` tetap berwarna oranye-merah jelas (**`+0,37`**) dan `US10Y` (**`+0,18`**), sedangkan `Fed_Rate` jadi abu-abu (**`+0,04`**) karena seperti gambar tangga di Slide 3 tadi, hampir tiap hari perubahan `Fed_Rate` nilainya nol!

* **c) Skrip Bicara ("Cara Ngomong" — Rizqi):**
  > *"Terima kasih Fadhil. Di Slide 4 ini kelihatan kenapa kami menampilkan dua heatmap sekaligus. Kalau cuma lihat kotak kiri yang merah tua semua, orang gampang menyimpulkan US10Y korelasinya 0,82 dan Fed Rate 0,57 ke Rupiah. Padahal itu tercampur efek tren jangka panjang karena ketiganya sama-sama naik sejak 2021. Begitu efek trennya kita kupas di kotak kanan menggunakan perubahan harian First Difference — dengan mencocokkan penutupan pasar AS semalam ke pasar Rupiah hari ini — warnanya jadi lebih jujur: penggerak langsung harian Rupiah yang paling kuat ternyata perubahan Indeks Dolar DXY sebesar +0,37 dan yield US10Y sebesar +0,18, sedangkan Fed Rate warnanya abu-abu 0,04 karena memang jarang berubah dari hari ke hari."*

---

### SLIDE 5 — Uji Stasioneritas (ADF) & 4 Uji Asumsi Klasik OLS
**Pembicara:** Rizqi Bagas Wicaksono (`20240801187`)

* **a) Poin Siap Salin ke PPT/Canva:**
  * **1. Stasioneritas (ADF):** Data *Level* Tidak Stasioner ($p > 0,22$) $\to$ gugur; Data *First Difference* ($\Delta$) **100% Stasioner ($p = 0,0000$)** $\to$ **Model 2 ($\Delta$) dipilih jadi Model Utama**.
  * **2. Multikolinearitas (VIF):** Di Model 2 nilai **VIF `1,00` – `1,15` (< 10)** $\to$ **Lolos** bebas multikolinearitas.
  * **3. Heteroskedastisitas (Breusch-Pagan):** Di Model 2 nilai **$p = 0,1656$ (> 0,05)** $\to$ **Lolos** homoskedastisitas.
  * **4. Autokorelasi & Normalitas:** DW membaik dari `0,071` ke **`2,467`**, namun **Breusch-Godfrey masih $p = 0,0000$**, sehingga **autokorelasi sisa ditangani dengan HAC (Newey-West)**.

* **b) Gambar di Slide (`05_diagnostik_asumsi_klasik.png`):**

![Diagnostik 4 Uji Asumsi Klasik OLS](../output/figures/05_diagnostik_asumsi_klasik.png)

* **d) Bedah Visual 4 Panel Gambar Ini — Apa Arti Masing-masing Kotak?**
  1. **Kiri Atas (Histogram Biru — Normalitas):** Bentuknya sudah simetris seperti lonceng tepat di tengah angka `0` (artinya rata-rata tebakan tidak berat sebelah), tapi puncaknya agak lancip dan kakinya melebar ke kiri-kanan sampai $\pm$Rp300. Itu artinya di hari biasa kurs cuma goyang puluhan Rupiah, tapi sesekali ada hari "kejutan berita besar" yang bikin kurs loncat ratusan Rupiah.
  2. **Kanan Atas (Normal Q-Q Plot — Normalitas):** Titik-titik biru menempel rapi di garis lurus merah di bagian tengah (`-2` sampai `+2`), lalu melengkung menjauh di ujung bawah dan ujung atas. Lengkungan di kedua ujung itu adalah visualisasi dari fenomena *"ekor gemuk"* (*kurtosis 7,80*) khas data pasar uang. Karena sampel kita besar ($N = 1.548 \gg 30$), menurut *Dalil Limit Pusat* regresi OLS tetap valid.
  3. **Kiri Bawah (Titik-titik Ungu `Residual vs Fitted` — Heteroskedastisitas):** Kita mengecek apakah sebaran titik ungunya membentuk **corong/kipas melebar** ke satu sisi. Di gambar ini titik-titiknya mengumpul bulat merata di sekitar garis merah `0` tanpa pola corong — ini bukti visual bahwa errornya stabil (**lolos uji Breusch-Pagan $p = 0,1656 > 0,05$**).
  4. **Kanan Bawah (Garis Merah vs Garis Hijau — Autokorelasi):** **Ini panel paling penting!** Lihat **garis merah (`OLS Level, DW=0.07`)**: bentuknya bergelombang panjang naik-turun lambat (kalau di tahun 2022 errornya di bawah nol, berbulan-bulan nyangkut di bawah nol terus = penyakit autokorelasi tren!). Bandingkan dengan **garis hijau (`OLS First Diff Δ, DW=2.47`)**: begitu di-*differencing*, gelombang panjangnya lenyap dan garis hijau langsung bergetar rapat bolak-balik melewati garis nol! Sisa getaran pantulan pendeknya (yang terdeteksi uji Breusch-Godfrey $p < 0,05$) langsung diamankan pakai **HAC**.

* **c) Skrip Bicara ("Cara Ngomong" — Rizqi):**
  > *"Di Slide 5 ini bukti visual kenapa kami tidak memakai OLS Level sebagai kesimpulan utama. Lihat kotak kanan bawah: garis merah itu adalah error dari OLS Level dengan Durbin-Watson 0,07 — kelihatan bergelombang panjang jauh dari garis nol karena datanya tidak stasioner menurut uji ADF. Begitu kami ubah ke Model 2 First Difference yang garis hijau, gelombang trennya langsung hilang dan error bergetar rapi di sekitar nol dengan DW 2,47. Di kotak kiri bawah, sebaran titik ungunya juga tidak membentuk corong melebar, selaras dengan uji Breusch-Pagan p-value 0,1656 yang artinya lolos heteroskedastisitas, serta VIF-nya cuma 1,0 sampai 1,15. Karena uji Breusch-Godfrey masih mendeteksi sisa autokorelasi jangka pendek, standard error Model 2 kami koreksi dengan metode robust Newey-West atau HAC."*

---

### SLIDE 6 — Hasil Uji Hipotesis Utama (Model 2: OLS First Difference + HAC)
**Pembicara:** Rizqi Bagas Wicaksono (`20240801187`)

* **a) Poin Siap Salin ke PPT/Canva:**
  * **Dasar Kesimpulan Utama (`Model_2_FirstDiff_HAC`):** $\Delta \text{USD\_IDR}_t = 2,05 + 30,10\,\Delta\text{Fed\_Rate}_{t-1} + 56,70\,\Delta\text{DXY}_{t-1} + 71,91\,\Delta\text{US10Y}_{t-1}$
  * **Uji F Simultan:** **$p = 0,0000$ (< 0,05)**, **$R^2 = 13,80\%$** $\to$ Ketiga variabel bersama-sama signifikan memengaruhi perubahan harian kurs Rupiah.
  * **`DXY` Signifikan ($p = 0,0000$, $z = 11,87$):** DXY naik **1 poin** semalam $\to$ besoknya Rupiah melemah **+Rp56,70**.
  * **`US10Y` Signifikan ($p = 0,0249$, $z = 2,24$):** Yield AS naik **1% (100 bps)** $\to$ Rupiah melemah **+Rp71,91**.
  * **`Fed_Rate` Tidak Signifikan Langsung ($p = 0,5386$, $\beta = +30,10$):** Tandanya positif sesuai teori, namun efek hariannya sudah diserap lebih dulu oleh `US10Y` dan `DXY`.

* **b) Tabel di Slide (dari `ringkasan_uji_hipotesis.csv` — Fokus Model 2 Utama vs Pembanding Model 1):**

| Model & Peran | Variabel | Koefisien ($\beta$) | Std. Err (HAC) | $z$-stat | *p-value* | Signifikan ($\alpha=5\%$) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **Model 2: First Diff $\Delta$ + HAC** *(Dasar Kesimpulan Utama)* | `const` | +2,0451 | 1,2523 | 1,633 | 0,1024 | Tidak |
| **Model 2: First Diff $\Delta$ + HAC** *(Dasar Kesimpulan Utama)* | **`Fed_Rate`** | **+30,1043** | 48,9525 | 0,615 | 0,5386 | **Tidak (Efek Tidak Langsung)** |
| **Model 2: First Diff $\Delta$ + HAC** *(Dasar Kesimpulan Utama)* | **`DXY`** | **+56,6955** | 4,7770 | 11,868 | **0,0000** | **Ya (Sangat Signifikan)** |
| **Model 2: First Diff $\Delta$ + HAC** *(Dasar Kesimpulan Utama)* | **`US10Y`** | **+71,9100** | 32,0651 | 2,243 | **0,0249** | **Ya (Signifikan)** |
| *Model 1: Level + HAC (Pembanding Non-Stasioner)* | *`Fed_Rate` / `DXY` / `US10Y`* | *-330,49 / -90,07 / +1561,94* | *-* | *-* | *0,0000* | *Bias Tanda Terbalik (Spurious)* |

* **d) Cara Baca Tabel Ini — Kenapa Model 2 Jauh Lebih Masuk Akal dari Model 1?**
  * Lihat baris bawah (*Model 1 Level*): koefisien `Fed_Rate` malah **minus 330** dan `DXY` **minus 90** (masa Dolar menguat bikin Rupiah menguat? Itu bukti nyata *spurious regression* karena data tidak stasioner!).
  * Begitu pakai **Model 2 (First Difference + HAC)** di baris atas, **ketiga koefisien langsung bertanda POSITIF (+30,10; +56,70; +71,91)** sesuai teori ekonomi! Dan variabel yang paling kuat menggerakkan Rupiah sehari-hari terbukti **`DXY`** ($z = 11,87$) dan **`US10Y`** ($z = 2,24$).

* **c) Skrip Bicara ("Cara Ngomong" — Rizqi):**
  > *"Nah di Slide 6 ini terlihat jelas kenapa Model 2 First Difference wajib dijadikan dasar kesimpulan utama. Kalau tadi kita nekat pakai OLS Level di baris bawah, koefisien Fed Rate dan DXY tandanya malah minus — bertolak belakang sama teori ekonomi akibat regresi lancung. Sebaliknya pada Model 2 yang sudah stasioner dan dikoreksi HAC, semua koefisiennya positif sesuai teori ekonomi, dengan Uji F signifikan p-value 0,0000 dan R-squared 13,8%. Secara parsial, setiap indeks Dolar DXY naik 1 poin semalam di New York, kurs Rupiah besoknya melemah 56,70 Rupiah. Kenaikan yield US10Y sebesar 1 persen juga signifikan melemahkan Rupiah hampir 72 Rupiah. Sedangkan Fed Rate tidak signifikan secara langsung di pergerakan harian karena ekspektasi suku bunga sudah diperdagangkan lebih dulu oleh pasar lewat US10Y dan DXY. Selanjutnya bagian prediksi XGBoost akan dijelaskan oleh Zefhana."*

---

### SLIDE 7 — Evaluasi Prediksi Awal: Kenapa Model Statis Gagal ($R^2$ Minus)?
**Pembicara:** Zefhana Ananda (`20240801047`)

* **a) Poin Siap Salin ke PPT/Canva:**
  * **Pembagian Data Uji:** 80% *Train* (Jan 2021 – Okt 2025, 1.240 hari) vs 20% *Test* (Okt 2025 – Des 2026, 310 hari).
  * **Hasil Model Statis ($Y_t = f(X_t)$ tanpa *differencing/lag*):**
    * OLS Statis: **RMSE Rp1.105,00** | **$R^2 = -2,4023$**
    * XGBoost Statis: **RMSE Rp1.673,24** | **$R^2 = -6,8011$**
  * **Alasan Gagal:** Pohon keputusan **XGBoost mustahil menebak di atas nilai maksimum data *Train* (Rp17.052)** ketika kurs aktual 2026 naik ke **Rp18.427**.

* **b) Gambar di Slide (`03_prediksi_vs_aktual.png` — Fokus Lihat PANEL A Bagian Atas):**

![Komparasi Prediksi OLS vs XGBoost Panel A dan B](../output/figures/03_prediksi_vs_aktual.png)

* **d) Bedah Visual PANEL A (Atas) — Kenapa Garis Oranye & Biru Jauh di Bawah Garis Hitam?**
  1. **Garis Hitam (`Aktual USD/IDR`):** Kurs asli di masa Test (akhir 2025–2026) yang terus menanjak dari Rp16.550 menembus **Rp18.427**.
  2. **Garis Titik-titik Merah Mendatar (`Batas Maksimum Data Train Rp17.052`):** Ini "langit-langit" angka kurs tertinggi yang pernah dilihat model selama latihan 2021–Okt 2025.
  3. **Garis Oranye (`XGBoost Statis`, $R^2 = -6,80$):** Kenapa bukannya naik mengikuti garis hitam, malah **ambles datar di kisaran Rp15.700 – Rp16.200**? Ada 2 sebab: *(a)* Pohon keputusan XGBoost hanya bisa menebak rata-rata angka yang pernah ada di data latihan, jadi **mustahil menembus garis merah Rp17.052**; *(b)* Karena suku bunga The Fed di 2026 turun ke ~3,88% (angka yang sama seperti akhir tahun 2022), XGBoost mengira kita sedang berada di tahun 2022 waktu kurs Rupiah masih Rp15.800!
  4. **Garis Biru (`OLS Statis`, $R^2 = -2,40$):** Masih sedikit lebih mending dari XGBoost karena persamaan garis lurus bisa diteruskan, tapi tetap meleset ~Rp1.100 di bawah garis hitam karena ditarik turun oleh koefisien negatif `Fed_Rate` yang bias tadi.

* **c) Skrip Bicara ("Cara Ngomong" — Zefhana):**
  > *"Terima kasih Rizqi. Sekarang kita lihat Panel A bagian atas pada grafik ini untuk menjawab: apa jadinya kalau kurs langsung diprediksi pakai data level statis? Garis hitam adalah kurs asli di periode Test 2025–2026 yang naik sampai Rp18.427, melewati garis putus-putus merah Rp17.052 yang merupakan rekor kurs tertinggi selama masa latihan Train. Perhatikan garis oranye milik XGBoost Statis yang malah nyungsep di kisaran Rp15.800 dengan R-squared minus 6,80. Ini membuktikan kelemahan mendasar algoritma pohon keputusan: XGBoost tidak bisa melakukan ekstrapolasi di luar batas angka data latihannya, dan karena bunga The Fed di 2026 turun ke angka yang mirip tahun 2022, XGBoost tertipu mengira kurs Rupiah masih Rp15.800 seperti tahun 2022."*

---

### SLIDE 8 — Model Time-Series ($\Delta$ + Lag) vs Pembanding *"Kurs Kemarin"*
**Pembicara:** Zefhana Ananda (`20240801047`)

* **a) Poin Siap Salin ke PPT/Canva:**
  * **Perbaikan Time-Series:** Model memprediksi perubahan stasioner $\Delta Y_t$ + *lag*, lalu direkonstruksi ($\hat{Y}_t = Y_{t-1} + \widehat{\Delta Y}_t$).
  * **Uji Kejujuran vs *Baseline Kurs Kemarin*:** Tebakan *"kurs hari ini = kurs kemarin"* saja sudah menghasilkan **$R^2 = 0,9858$**, **MAPE 0,27%**, dan **RMSE Rp71,41**.
  * **Bukti Model Menang atas Kurs Kemarin (Lihat RMSE & $R^2_\Delta$):**
    * *Baseline Kurs Kemarin:* RMSE **Rp71,41** | $R^2_\Delta = \mathbf{-0,0070}$ (~0%)
    * **OLS Dinamis ($\Delta$+Lag):** RMSE **Rp67,53** | MAPE **0,26%** | $R^2 = 0,9873$ | **$R^2_\Delta = \mathbf{9,96\%}$**
    * **XGBoost Dinamis ($\Delta$+Lag):** RMSE **Rp66,62** | MAPE **0,25%** | $R^2 = 0,9876$ | **$R^2_\Delta = \mathbf{12,38\%}$** *(Paling Akurat!)*

* **b) Visual di Slide: Fokus Lihat PANEL B Bagian Bawah dari `03_prediksi_vs_aktual.png` + Tabel `perbandingan_model.csv`:**

| Model & Pendekatan | RMSE (Rp) | MAE (Rp) | MAPE (%) | $R^2$ (Level) | $R^2_\Delta$ (Perubahan Harian) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| OLS *(Statis - Level)* | 1.105,00 | 1.024,17 | 5,82% | -2,4023 | - |
| XGBoost *(Statis - Level)* | 1.673,24 | 1.524,57 | 8,64% | -6,8011 | - |
| *Baseline Naif (Kurs Kemarin)* | *71,41* | *47,45* | *0,27%* | *0,9858* | *-0,0070 (~0%)* |
| **OLS *(Time-Series $\Delta$ + Lag)*** | **67,53** | **45,05** | **0,26%** | **0,9873** | **0,0996 (10,0%)** |
| **XGBoost *(Time-Series $\Delta$ + Lag)*** | **66,62** | **44,05** | **0,25%** | **0,9876** | **0,1238 (12,4%)** |

* **d) Bedah Visual PANEL B (Bawah) — Kenapa Semua Garisnya Nempel Rapat Banget?**
  1. **Kenapa di Panel B garis Hitam, Abu-abu, Biru, dan Hijau kelihatan berhimpitan rapat mengikuti tren naik sampai Rp18.427?** Karena sekarang model tidak menebak dari nol, melainkan berdiri di atas posisi kurs kemarin ($Y_{t-1}$) lalu menebak **berapa puluh Rupiah naik/turunnya hari ini ($\widehat{\Delta Y}_t$)**. Karena perubahan harian (~Rp45) jauh lebih kecil dibanding rentang sumbu Y (Rp16.500–Rp18.500), secara visual garisnya menempel mengikuti kurs aktual dengan mulus!
  2. **Kenapa harus ada garis abu-abu `Baseline Kurs Kemarin`?** Karena garisnya sama-sama menempel, kalau kita cuma memamerkan $R^2 = 0,9876$, itu tidak jujur — sebab garis abu-abu *Kurs Kemarin* saja $R^2$-nya sudah `0,9858`!
  3. **Di mana letak kemenangan OLS & XGBoost di gambar itu?** Pada ketepatan menebak **arah belokan harian**! Garis abu-abu *Kurs Kemarin* selalu **telat 1 hari** setiap kurs melonjak/turun (RMSE **Rp71,41**, kemampuan menebak perubahan $R^2_\Delta = 0\%$). Sedangkan garis biru **OLS Dinamis** dan terutama garis hijau **XGBoost Dinamis** mampu mengantisipasi sebagian lonjakan harian dari sinyal `DXY` & `US10Y`, sehingga RMSE turun ke **Rp67,53** dan **Rp66,62** ($R^2_\Delta$ naik ke **10,0%** dan **12,4%**)!

* **c) Skrip Bicara ("Cara Ngomong" — Zefhana):**
  > *"Sekarang bandingkan dengan Panel B di bagian bawah setelah kami ubah ke kerangka Time-Series First Difference ditambah fitur lag. Kelihatan garis prediksi biru dan hijau langsung menempel rapi mengikuti kenaikan kurs aktual sampai Rp18.400-an dengan MAPE sekitar 0,25%. Tapi di sini kami juga menyertakan garis abu-abu Baseline Kurs Kemarin sebagai pembanding yang jujur. Kenapa? Karena menebak 'kurs hari ini sama dengan kurs kemarin' saja sudah menghasilkan R-squared 0,9858 dan RMSE Rp71,41 — artinya angka R-squared 0,987 sebagian besar memang bawaan dari kurs kemarin. Namun saat kita adu murni kemampuan menebak perubahan hariannya lewat kolom R-squared Delta di tabel, tebakan kurs kemarin nilainya 0%, sedangkan OLS Dinamis mampu menjelaskan 10% perubahan harian dengan RMSE turun ke Rp67,53, dan XGBoost Dinamis menjadi juara dengan menjelaskan 12,4% perubahan harian serta menekan RMSE ke Rp66,62."*

---

### SLIDE 9 — Feature Importance XGBoost
**Pembicara:** Zefhana Ananda (`20240801047`)

* **a) Poin Siap Salin ke PPT/Canva:**
  * **Panel Kiri (Statis - Oranye):** XGBoost terlalu bergantung pada level `Fed_Rate` (>55%) $\to$ penyebab tertipu saat bunga turun di 2026.
  * **Panel Kanan (Time-Series - Hijau):** **`d_DXY_lag1` menjadi fitur #1 (`31,79%`)**, diikuti `d_USD_IDR_lag1` (`14,79%`) dan `Fed_Rate_lag1` (`9,91%`).
  * **Kenapa `d_Fed_Rate` nilainya `0%` di kanan?** Karena perubahan harian bunga The Fed hampir selalu nol, sedangkan efek rezim bunganya sudah diwakili `Fed_Rate_lag1`.
  * **Sinkron dengan OLS:** Juara #1 di XGBoost (`d_DXY_lag1`) **sama persis** dengan variabel paling signifikan di Uji t Model 2 OLS!

* **b) Gambar di Slide (`04_feature_importance.png`):**

![Feature Importance XGBoost Statis vs Time-Series](../output/figures/04_feature_importance.png)

* **d) Bedah Visual Gambar Ini — Kenapa Urutan Batang Kiri & Kanan Berubah Total?**
  1. **Batang Oranye (Kiri — Model Statis):** Batang `Fed_Rate` panjang sendirian sampai `0,57` (57%), sedangkan `DXY` pendek banget (`0,07`). Ini menjelaskan secara visual **kenapa XGBoost Statis tadi hancur di Slide 7**: dia terlalu menghafal angka `Fed_Rate` masa latihan!
  2. **Batang Hijau (Kanan — Model Time-Series $\Delta + \text{Lag}$):** Begitu disuruh menebak perubahan harian kurs, XGBoost langsung cerdas: batang terpanjang nomor satu adalah **`d_DXY_lag1` (`0,318` / 31,8%)** — yaitu perubahan Indeks Dolar AS sesi semalam! Nomor dua adalah **`d_USD_IDR_lag1` (`14,8%`)** yaitu koreksi kurs kemarin, dan batang paling bawah `d_Fed_Rate` panjangnya **nol** karena setiap hari bunga Fed jarang berubah. Ini bukti keren bahwa dua metode yang cara kerjanya beda total (rumus statistik OLS vs pohon algoritma XGBoost) berujung pada kesimpulan ekonomi yang sama!

* **c) Skrip Bicara ("Cara Ngomong" — Zefhana):**
  > *"Grafik Feature Importance di Slide 9 ini menjelaskan apa yang terjadi di balik layar XGBoost. Pada grafik oranye sebelah kiri, kelihatan waktu modelnya masih statis, XGBoost terlalu menghafal level Fed Rate sampai lebih dari 55%, makanya dia langsung salah tebak waktu bunga The Fed turun di 2026. Sebaliknya pada grafik hijau sebelah kanan untuk Model Time-Series, batang yang paling panjang dengan bobot hampir 32% adalah d_DXY_lag1 — perubahan indeks Dolar AS sesi semalam — disusul perubahan kurs kemarin sebesar 14,8%, sedangkan perubahan harian Fed Rate di paling bawah nilainya nol karena jarang bergerak. Jadi temuan algoritma XGBoost ini memvalidasi hasil Uji t regresi OLS tadi bahwa DXY sesi semalam adalah penggerak harian utama kurs Rupiah."*

---

### SLIDE 10 — Kesimpulan Akhir
**Pembicara:** Zefhana Ananda (`20240801047`)

* **a) Poin Siap Salin ke PPT/Canva:**
  * **1. Dasar Metodologi Valid:** Data *level* terbukti tidak stasioner, sehingga kesimpulan pengaruh wajib didasarkan pada **Model 2 (OLS *First Difference* + Robust HAC)** yang stasioner, bebas multikolinearitas, dan homoskedastis.
  * **2. Pengaruh Makro AS ke Rupiah:** Secara simultan signifikan ($p < 0,001$, $R^2 = 13,80\%$); secara parsial kenaikan **`DXY` (+Rp56,70/poin)** dan **`US10Y` (+Rp71,91/%)** signifikan melemahkan Rupiah, sedangkan efek harian `Fed_Rate` bekerja tidak langsung lewat pasar obligasi & valas.
  * **3. OLS vs XGBoost vs Kurs Kemarin:** XGBoost gagal ekstrapolasi pada data level non-stasioner, namun pada kerangka stasioner ($\Delta + \text{Lag}$) **XGBoost menjadi model paling akurat** (**RMSE Rp66,62**, **MAPE 0,25%**, **$R^2_\Delta = 12,38\%$**), mengungguli **OLS** (**RMSE Rp67,53**, **$R^2_\Delta = 9,96\%$**) maupun *Baseline Kurs Kemarin* (**RMSE Rp71,41**).
* **b) Visual di Slide:** Dua kotak ringkasan singkat (*Temuan Pengaruh OLS Model 2* & *Temuan Prediksi XGBoost vs OLS*).
* **c) Skrip Bicara ("Cara Ngomong" — Zefhana):**
  > *"Sebagai penutup di Slide 10, kesimpulan kelompok kami ada tiga. Pertama, untuk data deret waktu kurs yang tidak stasioner, inferensi wajib menggunakan Model 2 First Difference dengan koreksi HAC agar terhindar dari regresi lancung. Kedua, penguatan Indeks Dolar DXY dan kenaikan yield obligasi AS 10 tahun terbukti berpengaruh positif dan signifikan melemahkan Rupiah, sementara kebijakan suku bunga The Fed ditransmisikan secara tidak langsung melalui ekspektasi pasar pada kedua instrumen tersebut. Ketiga, dalam hal prediksi, meskipun sebagian besar R-squared level berasal dari posisi kurs kemarin, transformasi stasioner membuat OLS dan terutama XGBoost berhasil melampaui akurasi tebakan kurs kemarin dengan menurunkan RMSE dari Rp71,41 menjadi Rp66,62. Sekian presentasi Kelompok 8, terima kasih banyak, kami siap menerima pertanyaan."*

---

## BAGIAN 2: KAMUS ANGKA & ISTILAH "BAHASA MANUSIA"
*(Pegangan wajib buat bertiga biar paham luar-dalam semua angka & istilah tanpa bingung jargon rumit)*

0. **Kenapa Namanya *"Yield Obligasi AS 10 Tahun (`US10Y`)"* Padahal Data Kita Cuma 6 Tahun (2021–2026)?**
   * *Artinya:* **"10 Tahun" itu adalah nama jenis produk surat utangnya (masa jatuh tempo / tenor kontrak obligasinya), BUKAN panjang minimal tahun data penelitian!**
   * *Analogi gampang:* Persis seperti kita meneliti **"perubahan bunga KPR Rumah Tenor 15 Tahun"** selama tahun 2021–2026. Walaupun KPR-nya berjangka 15 tahun, angka suku bunganya diumumkan dan berubah setiap waktu. Pemerintah AS menerbitkan berbagai jenis surat utang (tenor 2 tahun, **10 tahun**, 30 tahun), dan surat utang **tenor 10 tahun (`US10Y`)** ini diperjualbelikan investor **setiap hari** di bursa dunia sehingga *yield* (imbal hasil `%` per tahunnya) bergerak naik-turun **setiap hari**. Tenor 10 tahun dipilih karena merupakan **tolok ukur standar global (*global benchmark*)** yang paling memengaruhi arus modal keluar-masuk negara berkembang seperti Indonesia.

1. **Uji ADF (`p > 0,22` di Level vs `p = 0,0000` di First Difference):**
   * *Artinya:* Cek apakah datanya "jalan terus naik/turun tanpa patokan rata-rata tetap" atau "stabil bolak-balik di sekitar angka nol". Kalau `p < 0,05` berarti **Stasioner (stabil & aman diregresi)**. Data mentah kita `p > 0,22` (nggak stabil), makanya kita ambil **selisih perubahan hariannya ($\Delta$)** yang `p = 0,0000` (stabil 100%).
2. **VIF (`1,003` – `1,150` di Model 2; `1,888` – `4,778` di Model 1):**
   * *Artinya:* Cek apakah sesama variabel penjelas ($X_1, X_2, X_3$) "kembar/tumpang tindih". Batas bahayanya `> 10` (waspada `> 5`). Angka `1,00 – 1,15` di Model 2 artinya **ketiga variabel perubahan harian hampir tidak tumpang tindih sama sekali (aman total)**.
3. **Uji Breusch-Pagan (`p = 0,1656` di Model 2 vs `p = 0,0000` di Model 1):**
   * *Artinya:* Cek apakah tebakan melesetnya (error/residual) makin lama makin melebar membentuk corong atau stabil merata. Di uji ini kita justru **mengincar `p > 0,05` (Homoskedastis = error stabil)**. Model 2 punya `p = 0,1656 > 0,05` $\rightarrow$ **Lolos!**
4. **Durbin-Watson (`2,467` di Model 2 vs `0,071` di Model 1) & Breusch-Godfrey (`p = 0,0000`) + HAC:**
   * *Artinya:* Cek apakah error hari ini masih "nyangkut/nular" dari error hari-hari kemarin (*autokorelasi*). Angka DW idealnya `2,0`. Di Model 1 angkanya `0,071` (parah banget karena tren). Di Model 2 angkanya `2,467` (penyakit trennya sembuh), **tapi** waktu dicek lebih teliti sampai 5 hari ke belakang pakai uji **Breusch-Godfrey**, `p-value`-nya masih `0,0000` (< 0,05), artinya masih ada sisa pantulan harian. Solusi resminya: pakai **HAC (Newey-West)**, yaitu pengaman yang otomatis menyesuaikan *standard error* supaya *p-value* Uji t kita tetap akurat walau ada sisa autokorelasi.
5. **Uji F (`p = 0,0000`) dan Uji t/z Model 2 (`DXY p = 0,0000`, `US10Y p = 0,0249`, `Fed_Rate p = 0,5386`):**
   * *Artinya:* Uji F mengecek **"kalau bertiga bareng-bareng ngaruh nggak?"** (`p = 0,0000 < 0,05` = ngaruh banget!). Uji t/z mengecek **"masing-masing sendirian ngaruh nggak?"**: `DXY` (`+56,70`) dan `US10Y` (`+71,91`) punya `p < 0,05` (positif & signifikan melemahkan Rupiah), sedangkan `Fed_Rate` `p = 0,5386` (>= 0,05, efek langsung hariannya nggak signifikan karena sudah diwakili pergerakan obligasi & Dolar).
6. **$R^2$ Model 2 = `0,1380` (13,80%):**
   * *Artinya:* **13,8% naik-turunnya perubahan kurs Rupiah dari hari ke hari** bisa dijelaskan oleh perubahan semalam di `DXY`, `US10Y`, dan `Fed_Rate` (sisanya 86,2% dipengaruhi faktor domestik RI seperti intervensi Bank Indonesia, BI Rate, arus modal lokal, dan sentimen global lain). Di data perubahan harga harian pasar keuangan, angka 13,8% itu sudah tergolong tinggi dan jujur!
7. **Kenapa $R^2$ Model Statis Bisa Minus (`-2,4023` di OLS & `-6,8011` di XGBoost)?**
   * *Artinya:* $R^2$ membandingkan tebakan model kita dengan tebakan super sederhana *"tebak saja nilai rata-rata data Test terus tiap hari"*. Kalau $R^2$ **minus**, artinya tebakan model kita **lebih meleset daripada sekadar menebak rata-rata data Test** — gara-gara kurs 2026 naik ke Rp18.000+ tapi model statis masih menebak di Rp15.800–Rp16.400.
8. **Baseline Kurs Kemarin (`RMSE Rp71,41`, `R² 0,9858`, `R²_Δ -0,0070`) vs OLS Dinamis (`RMSE Rp67,53`, `R²_Δ 9,96%`) vs XGBoost Dinamis (`RMSE Rp66,62`, `R²_Δ 12,38%`):**
   * *Artinya:*
     * **RMSE (Rp):** Rata-rata melesetnya dalam Rupiah (makin kecil makin jago: Rp71,41 $\to$ turun ke Rp67,53 di OLS $\to$ turun lagi ke **Rp66,62** di XGBoost).
     * **MAPE (%):** Rata-rata persentase melesetnya (cuma meleset **0,25%** dari harga kurs aktual!).
     * **$R^2$ Level (`0,9858` vs `0,9876`):** Kelihatan hampir 99% karena kurs hari ini memang 98,6% mirip kurs kemarin.
     * **$R^2_\Delta$ (`~0%` vs `10,0%` vs `12,4%`):** Pengukur kejujuran yang paling adil — murni menilai seberapa jago model menebak **selisih naik/turunnya kurs hari-$t$ dibanding kemarin**. Kurs kemarin nilainya 0%, OLS 10,0%, dan XGBoost menang di 12,4%!

---

## BAGIAN 3: Q&A PERTANYAAN JEBAKAN DOSEN (JAWABAN SINGKAT 2–3 KALIMAT)

1. **Dosen / Teman: *"Data kalian kan cuma 6 tahun (2021–2026), kok bisa memakai variabel Yield Obligasi AS 10 Tahun (`US10Y`)? Bukannya belum 10 tahun?"***
   * **Jawaban:** *"Angka '10 Tahun' pada `US10Y` itu merujuk pada **tenor atau masa jatuh tempo instrumen surat utangnya**, Pak/Bu, bukan panjang periode data penelitian. Surat utang AS tenor 10 tahun ini diperdagangkan aktif di pasar sekunder setiap hari sehingga kuotasi *yield* hariannya berubah setiap hari kerja, dan tenor 10 tahun dipilih karena merupakan *benchmark* standar global yang paling memengaruhi pergerakan modal internasional ke Rupiah."*

2. **Dosen: *"Pada Model Dinamis (OLS & XGBoost Time-Series), apakah fitur makronya murni memakai lag $t-1$ (forecasting murni) atau ikut memakai perubahan hari-$t$ (nowcasting)?"***
   * **Jawaban Jujur:** *"Pada spesifikasi Model Dinamis prediktif kami, fiturnya menggabungkan *lag* historis ($t-1, t-2$) sekaligus perubahan makro pada tanggal $t$ (`d_DXY`, `d_US10Y`, `d_Fed_Rate`), sehingga secara ketat bersifat **estimasi bersyarat / nowcasting** (memprediksi kurs hari-$t$ dengan skenario kondisi makro AS hari-$t$ diketahui). Namun dari *Feature Importance* XGBoost terbukti lebih dari **74% bobot prediksi tetap berasal dari fitur masa lalu ($t-1$ dan $t-2$)**, terutama `d_DXY_lag1` sebesar 31,8%."*

3. **Dosen: *"Kenapa kesimpulan utamanya pakai Model 2 ($R^2 = 13,8\%$) dan bukan Model 1 OLS Level yang $R^2$-nya 85,8%?"***
   * **Jawaban:** *"Karena dari Uji ADF seluruh data Level tidak stasioner ($p > 0,22$), sehingga $R^2 = 85,8\%$ pada OLS Level adalah regresi lancung (*spurious regression*) yang membuat tanda koefisien `Fed_Rate` dan `DXY` terbalik negatif. Sesuai kaidah ekonometrika, kesimpulan kausal wajib diambil dari Model 2 (*First Difference*) yang sudah stasioner, homoskedastis, dan seluruh tanda koefisiennya positif sesuai teori ekonomi."*

4. **Dosen: *"Di tabel asumsi klasik Model 2, Durbin-Watson sudah 2,467 tapi kenapa Breusch-Godfrey masih $p = 0,0000$?"***
   * **Jawaban:** *"Transformasi *first difference* sudah menghilangkan autokorelasi positif berat akibat tren (DW naik dari `0,071` ke `2,467`), tetapi uji Breusch-Godfrey hingga lag ke-5 mendeteksi masih adanya autokorelasi sisa jangka pendek. Oleh sebab itu, seluruh pengujian hipotesis pada Model 2 kami koreksi menggunakan **standard error robust Newey-West (HAC)** agar *p-value* Uji t tetap valid dan tidak bias."*

5. **Dosen: *"Angka $R^2 = 0,9876$ pada prediksi XGBoost tinggi sekali, bukannya itu cuma efek kurs kemarin?"***
   * **Jawaban:** *"Betul sekali Pak/Bu, karena itu kami sengaja menampilkan baris pembanding **Baseline Naif (Kurs Kemarin)** yang memang sudah menghasilkan $R^2 = 0,9858$ dan RMSE Rp71,41. Namun ketika diukur pada kemampuan menebak perubahan hariannya ($R^2_\Delta$), tebakan kurs kemarin bernilai ~0%, sedangkan OLS Dinamis mencapai $R^2_\Delta = 10,0\%$ (RMSE Rp67,53) dan XGBoost mencapai $R^2_\Delta = 12,4\%$ (RMSE Rp66,62), membuktikan adanya peningkatan akurasi nyata di atas *random walk*."*

6. **Dosen: *"Kenapa `Fed_Rate` tidak signifikan secara harian di Model 2? Berarti kebijakan The Fed tidak memengaruhi Rupiah?"***
   * **Jawaban:** *"Tetap memengaruhi secara tidak langsung, Pak/Bu. Suku bunga The Fed hanya berubah beberapa kali setahun saat rapat FOMC, sementara ekspektasi pasar terhadap keputusan The Fed sudah diperdagangkan setiap hari lebih dulu melalui pergerakan *yield* obligasi `US10Y` dan indeks Dolar `DXY` yang terbukti signifikan."*

7. **Dosen: *"Jadi lebih bagus mana, Regresi Linear Berganda (OLS) atau XGBoost?"***
   * **Jawaban:** *"Keduanya unggul di fungsi yang berbeda: **OLS** jauh lebih unggul untuk **uji hipotesis dan interpretasi ekonomi** karena menghasilkan besaran koefisien Rupiah dan *p-value*, sedangkan **XGBoost** lebih unggul untuk **akurasi prediksi pada data yang sudah stasioner** (RMSE terendah Rp66,62 dan $R^2_\Delta$ tertinggi 12,38%) tetapi tidak boleh dipakai langsung pada data tren non-stasioner karena tidak bisa ekstrapolasi."*
