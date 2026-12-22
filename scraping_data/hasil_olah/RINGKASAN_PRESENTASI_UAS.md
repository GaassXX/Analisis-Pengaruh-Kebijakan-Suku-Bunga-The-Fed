# RINGKASAN HASIL ANALISIS & OUTPUT PROYEK UAS STATISTIK (KELOMPOK 8)

Seluruh hasil pengolahan data terbaru telah tersimpan dan tersinkronisasi penuh di folder `scraping_data/hasil_olah/`:

## 1. Daftar File Output
- `00_statistik_deskriptif.csv`: Tabel N (1.550), Mean, Std Dev, Min, Q1, Median, Q3, Max untuk keempat variabel.
- `01_tren_4_variabel.png`: Grafik panel 2x2 tren keempat variabel (`USD_IDR`, `Fed_Rate`, `DXY`, `US10Y`) periode 2021–2026 beserta batas *Train/Test* (`2025-10`).
- `02_heatmap_korelasi.png`: Heatmap Korelasi Pearson (Data Level vs *First Difference* dengan penyesuaian zona waktu pasar AS $t-1 \to$ Rupiah $t$).
- `03_prediksi_vs_aktual.png`: Komparasi prediksi pada Data Test 20% terbaru (Panel A: Model Statis vs Panel B: *Baseline Kurs Kemarin* vs Model Time-Series $\Delta + \text{Lag}$).
- `04_feature_importance.png`: *Feature Importance* XGBoost (Model Statis vs Model Time-Series $\Delta + \text{Lag}$).
- `05_diagnostik_asumsi_klasik.png`: Plot Histogram Residual, Q-Q Plot Normalitas, Residual vs Fitted, dan Perbandingan Autokorelasi Residual.
- `uji_stasioneritas_adf.csv`, `vif.csv`, `ringkasan_asumsi_klasik.csv`, `uji_asumsi_klasik.txt`: Hasil lengkap Uji ADF & 4 Uji Asumsi Klasik.
- `ols_summary.txt` & `ringkasan_uji_hipotesis.csv`: Hasil Uji F, Uji t/z (HAC), dan $R^2$ dengan **Model 2 (`Model_2_FirstDiff_HAC`) sebagai Dasar Kesimpulan Utama**.
- `perbandingan_model.csv`: Tabel `RMSE_Rp`, `MAE_Rp`, `MAPE_%`, `R2`, dan `R2_Delta` (termasuk pembanding `Baseline Naif (Kurs Kemarin)`).

---

## 2. Angka Kunci (100% Sinkron di Seluruh Dokumen)

### A. Uji Stasioneritas & Asumsi Klasik (Dasar Pemilihan Model 2)
- **Uji ADF:** Data Level seluruh variabel tidak stasioner ($p > 0,22$); pada *First Difference* ($\Delta$) seluruh variabel stasioner ($p = 0,0000$).
- **VIF (Multikolinearitas):** Pada Model 2 ($\Delta$), VIF `1,003` – `1,150` (< 10, lolos).
- **Breusch-Pagan (Heteroskedastisitas):** Pada Model 2 ($\Delta$), $p = 0,1656$ (> 0,05, lolos homoskedastisitas).
- **Durbin-Watson & Breusch-Godfrey (Autokorelasi):** Pada Model 2 ($\Delta$), DW membaik ke `2,467` (dari `0,071` di Level), namun Breusch-Godfrey masih memiliki $p = 0,0000 < 0,05$; oleh karena itu **autokorelasi sisa ditangani dengan standard error robust Newey-West (HAC)**.

### B. Uji Hipotesis Utama — `Model_2_FirstDiff_HAC` ($R^2 = 0,1380$, Uji F $p = 0,0000$)
- `const`: `2,0451` ($z = 1,633$, $p = 0,1024$) — Tidak Signifikan
- `Fed_Rate` ($\Delta X_{t-1}$): `+30,1043` ($z = 0,615$, $p = 0,5386$) — Tidak Signifikan secara langsung pada fluktuasi harian
- `DXY` ($\Delta X_{t-1}$): `+56,6955` ($z = 11,868$, $p = 0,0000$) — **Signifikan**
- `US10Y` ($\Delta X_{t-1}$): `+71,9100` ($z = 2,243$, $p = 0,0249$) — **Signifikan**

### C. Perbandingan Akurasi Prediksi Data Test (20% Terbaru: 2025-10-09 s.d. 2026-12-18)
| Model & Pendekatan | RMSE (Rp) | MAE (Rp) | MAPE (%) | $R^2$ (Level) | $R^2_\Delta$ (Perubahan) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| OLS *(Statis - Level)* | 1.105,00 | 1.024,17 | 5,82% | -2,4023 | - |
| XGBoost *(Statis - Level)* | 1.673,24 | 1.524,57 | 8,64% | -6,8011 | - |
| *Baseline Naif (Kurs Kemarin)* | *71,41* | *47,45* | *0,27%* | *0,9858* | *-0,0070* |
| **OLS *(Time-Series $\Delta$ + Lag)*** | **67,53** | **45,05** | **0,26%** | **0,9873** | **0,0996** |
| **XGBoost *(Time-Series $\Delta$ + Lag)*** | **66,62** | **44,05** | **0,25%** | **0,9876** | **0,1238** |
