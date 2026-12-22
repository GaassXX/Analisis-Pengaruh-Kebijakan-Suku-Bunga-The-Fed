# RINGKASAN HASIL & PANDUAN PRESENTASI UAS STATISTIK

Seluruh hasil pengolahan data terbaru telah tersimpan di folder `hasil_olah/`:
- `00_statistik_deskriptif.csv`: Tabel N, Mean, Std Dev, Min, Q1, Median, Q3, Max.
- `01_tren.png` & `01_tren_4_variabel.png`: Grafik tren bersih (18 hari bad-tick Yahoo Finance sudah dikoreksi).
- `02_heatmap_korelasi.png`: Heatmap Korelasi Pearson (Data Level vs First Difference Zona Waktu AS t-1 -> RI t).
- `03_prediksi_vs_aktual.png`: Komparasi prediksi Data Test 20% terbaru (Panel A: Statis vs Panel B: Time-Series Δ + Lag).
- `04_feature_importance.png`: Feature Importance XGBoost (Statis vs Time-Series).
- `05_diagnostik_asumsi_klasik.png`: Plot Histogram Residual, Q-Q Plot, Residual vs Fitted, dan Autokorelasi Residual.
- `uji_stasioneritas_adf.csv`, `vif.csv`, `ringkasan_asumsi_klasik.csv`, `uji_asumsi_klasik.txt`: Hasil lengkap Uji ADF & 4 Uji Asumsi Klasik.
- `ols_summary.txt` & `ringkasan_uji_hipotesis.csv`: Hasil Uji F, Uji t/z (HAC), dan R² untuk OLS Level & OLS First Difference.
- `perbandingan_model.csv`: Tabel RMSE (Rp), MAE (Rp), MAPE (%), dan R² untuk OLS vs XGBoost.
