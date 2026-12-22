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

## Jalankan Langsung di Google Colab
Klik tombol **Open in Colab** di atas, lalu pilih menu **`Runtime` -> `Run all`**. Notebook sudah bersifat mandiri (*self-contained*): otomatis menginstal *library*, memuat dataset bersih (atau menarik ulang dari FRED & Yahoo Finance bila diperlukan), serta menampilkan seluruh tabel uji statistik dan grafik visualisasi.

---

## Variabel Penelitian
| Peran | Nama Kolom | Deskripsi | Sumber Data |
| :--- | :--- | :--- | :--- |
| **Target ($Y$)** | `USD_IDR` | Nilai Tukar Rupiah per 1 Dolar AS (Rp) | Yahoo Finance (`USDIDR=X`) |
| **Fitur ($X_1$)** | `Fed_Rate` | Suku Bunga Acuan The Fed / *Effective Federal Funds Rate* (%) | FRED (`DFF`) |
| **Fitur ($X_2$)** | `DXY` | Indeks Dolar AS (*US Dollar Index*) | Yahoo Finance (`DX-Y.NYB`) |
| **Fitur ($X_3$)** | `US10Y` | *Yield* Obligasi Pemerintah AS Tenor 10 Tahun (%) | FRED (`DGS10`) |

---

## Ringkasan Temuan Utama
1. **Uji Pengaruh (OLS Stasioner *First Difference* + Penyesuaian Zona Waktu AS $t-1 \to$ RI $t$):**
   * Seluruh variabel lolos uji stasioneritas **ADF** ($p = 0.0000$), bebas multikolinearitas (**VIF** `1.00`–`1.15` < 10), dan lolos uji homoskedastisitas **Breusch-Pagan** ($p = 0.1656 > 0.05$).
   * Secara simultan (**Uji F**, $p < 0.001$) ketiga variabel berpengaruh signifikan. Secara parsial (**Uji t/z Robust HAC**), penguatan **`DXY` (+Rp56,70/poin, $p < 0.001$)** dan kenaikan **`US10Y` (+Rp71,91/%, $p = 0.0249$)** signifikan melemahkan Rupiah, sedangkan dalam tren jangka panjang `US10Y` memiliki korelasi tertinggi ($r = 0.82$).
2. **Komparasi Akurasi Prediksi (Train 80% vs Test 20%):**
   * Pada model statis tanpa *differencing/lag*, XGBoost gagal melakukan ekstrapolasi ketika kurs menembus level tertinggi baru di tahun 2026 ($R^2 < 0$).
   * Setelah ditransformasi ke kerangka **Time-Series Dinamis ($\Delta + \text{Lag}$)**, akurasi meningkat drastis dan **XGBoost mengungguli OLS**:

| Model & Pendekatan | RMSE (Rp) | MAE (Rp) | MAPE (%) | $R^2$ (Data Test) |
| :--- | :---: | :---: | :---: | :---: |
| OLS *(Statis - Level)* | 1.105,00 | 1.024,17 | 5,82% | -2,4023 |
| XGBoost *(Statis - Level)* | 1.673,24 | 1.524,57 | 8,64% | -6,8011 |
| **OLS *(Time-Series $\Delta$ + Lag)*** | **67,53** | **45,05** | **0,26%** | **0,9873** |
| **XGBoost *(Time-Series $\Delta$ + Lag)*** | **66,62** | **44,05** | **0,25%** | **0,9876** |

---

## Struktur Repositori
```text
├── analisis_usd_idr_colab.ipynb          # Notebook interaktif siap jalan di Google Colab
├── panduan.md                            # Panduan lengkap 10 slide presentasi UAS & Q&A dosen
├── requirements.txt                      # Daftar dependensi Python
└── scraping_data/
    ├── scrape_clean.py                   # Skrip scraping FRED & Yahoo Finance + pembersih bad-tick
    ├── analisis.py                       # Skrip analisis statistik OLS, uji asumsi klasik & XGBoost
    ├── dataset_final_clean.csv           # Dataset bersih harian (2021-2026, 1.550 observasi)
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
