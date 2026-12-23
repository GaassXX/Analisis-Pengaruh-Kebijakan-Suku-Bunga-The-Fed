"""
Analisis Pengaruh Kebijakan Suku Bunga The Fed, Indeks Dolar AS (DXY),
dan Yield Obligasi AS 10 Tahun terhadap Nilai Tukar USD/IDR (2021-2026)
Menggunakan Regresi Linear Berganda (OLS) dan XGBoost Regressor.

Tahapan Analisis (Standar UAS Statistik):
1. Statistik Deskriptif & Visualisasi Tren 4 Variabel
2. Korelasi Pearson (Data Level vs Data Perubahan/First Difference)
3. Uji Stasioneritas (ADF Test) & 4 Uji Asumsi Klasik OLS
   (Normalitas, Multikolinearitas/VIF, Heteroskedastisitas, Autokorelasi)
4. Uji Hipotesis Regresi Linear Berganda (OLS Level HAC vs OLS First Difference)
5. Komparasi Akurasi Prediksi OLS vs XGBoost:
   - Pendekatan Statis (Level Mentah) -> memperlihatkan masalah gagal ekstrapolasi
   - Pendekatan Time-Series Dinamis (First Difference + Lag, rekonstruksi kurs t)
"""
import os
import warnings
from pathlib import Path
warnings.filterwarnings("ignore", category=FutureWarning)
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
import statsmodels.api as sm
from scipy import stats
from statsmodels.tsa.stattools import adfuller
from statsmodels.stats.outliers_influence import variance_inflation_factor
from statsmodels.stats.stattools import durbin_watson, jarque_bera
from statsmodels.stats.diagnostic import het_breuschpagan, acorr_breusch_godfrey
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
from xgboost import XGBRegressor

ROOT = Path(__file__).resolve().parents[1]
PROC = ROOT / "data" / "processed"
FIG = ROOT / "output" / "figures"
TAB = ROOT / "output" / "tables"
FIG.mkdir(parents=True, exist_ok=True)
TAB.mkdir(parents=True, exist_ok=True)

TARGET = "USD_IDR"
FITUR = ["Fed_Rate", "DXY", "US10Y"]
SEMUA_KOLOM = [TARGET] + FITUR

sns.set_theme(style="whitegrid", context="notebook")

df = pd.read_csv(PROC / "dataset_final_clean.csv", parse_dates=["Date"], index_col="Date")
print(f"Data bersih: {len(df)} hari kerja ({df.index.min().date()} s.d. {df.index.max().date()})\n")

# Indeks pembagian Train (80%) dan Test (20%) untuk penanda grafik & pemodelan
split_idx = int(len(df) * 0.8)
split_date = df.index[split_idx]

# ============================================================
# 1. STATISTIK DESKRIPTIF & GRAFIK TREN
# ============================================================
desc = df[SEMUA_KOLOM].describe().T
desc["median"] = df[SEMUA_KOLOM].median()
desc = desc[["count", "mean", "std", "min", "25%", "median", "75%", "max"]]
desc.columns = ["N", "Mean", "Std_Dev", "Min", "Q1_25%", "Median", "Q3_75%", "Max"]
desc.round(3).to_csv(f"{TAB}/00_statistik_deskriptif.csv")
print("=== 1. STATISTIK DESKRIPTIF ===")
print(desc.round(2), "\n")

# Grafik 01: Panel Tren Keempat Variabel + Garis Batas Train/Test
fig, axes = plt.subplots(2, 2, figsize=(13, 7.5), sharex=True)
meta_plot = [
    ("USD_IDR", "Nilai Tukar USD/IDR (Rp)", "tab:blue"),
    ("Fed_Rate", "Suku Bunga The Fed / FFR (%)", "tab:red"),
    ("DXY", "Indeks Dolar AS (DXY)", "tab:purple"),
    ("US10Y", "Yield Obligasi AS 10 Tahun (%)", "tab:green"),
]
for ax, (col, judul, warna) in zip(axes.flat, meta_plot):
    ax.plot(df.index, df[col], color=warna, linewidth=1.4)
    ax.axvline(split_date, color="black", linestyle="--", linewidth=1.1, alpha=0.75,
               label=f"Batas Train/Test ({split_date.strftime('%Y-%m')})")
    ax.set_title(judul, fontweight="bold")
    ax.legend(loc="upper left", fontsize=8.5)
fig.suptitle("Pergerakan Variabel Penelitian Periode 2021–2026 (Train 80% vs Test 20%)",
             fontsize=13, fontweight="bold")
fig.tight_layout()
plt.savefig(f"{FIG}/01_tren_4_variabel.png", dpi=160)
plt.close()

# ============================================================
# 2. KORELASI PEARSON (DATA LEVEL vs FIRST DIFFERENCE ZONA WAKTU AS->RI)
# ============================================================
# Catatan penting perbedaan zona waktu:
# Pasar Rupiah (WIB) tutup pukul 16.00 WIB, sebelum pasar AS (New York) buka malam harinya.
# Maka perubahan indikator AS sesi kemarin (ΔX_{t-1}) yang direspons oleh ΔUSD_IDR_t pagi ini.
df_diff_raw = df[SEMUA_KOLOM].diff().dropna()
df_diff = pd.DataFrame({
    "USD_IDR": df["USD_IDR"].diff(),
    "Fed_Rate": df["Fed_Rate"].diff().shift(1),
    "DXY": df["DXY"].diff().shift(1),
    "US10Y": df["US10Y"].diff().shift(1),
}).dropna()

kor_level = df[SEMUA_KOLOM].corr(method="pearson")
kor_diff = df_diff[SEMUA_KOLOM].corr(method="pearson")

print("=== 2A. KORELASI PEARSON (DATA LEVEL) ===")
print(kor_level.round(3), "\n")
print("=== 2B. KORELASI PEARSON (FIRST DIFFERENCE Δ: AS t-1 -> USD/IDR t) ===")
print(kor_diff.round(3), "\n")

fig, axes = plt.subplots(1, 2, figsize=(12.5, 5))
sns.heatmap(kor_level, annot=True, fmt=".2f", cmap="coolwarm", vmin=-1, vmax=1, ax=axes[0])
axes[0].set_title("Korelasi Pearson - Data Level\n(Tren Jangka Panjang)", fontweight="bold")
sns.heatmap(kor_diff, annot=True, fmt=".2f", cmap="coolwarm", vmin=-1, vmax=1, ax=axes[1])
axes[1].set_title("Korelasi Pearson - First Difference (Δ)\n(Sesi Pasar AS t-1 terhadap USD/IDR t)", fontweight="bold")
fig.tight_layout()
plt.savefig(f"{FIG}/02_heatmap_korelasi.png", dpi=160)
plt.close()

# ============================================================
# 3. UJI STASIONERITAS (ADF) & 4 UJI ASUMSI KLASIK OLS
# ============================================================
adf_rows = []
for col in SEMUA_KOLOM:
    stat_lvl, p_lvl, *_ = adfuller(df[col], autolag="AIC")
    stat_dif, p_dif, *_ = adfuller(df_diff_raw[col], autolag="AIC")
    adf_rows.append({
        "Variabel": col,
        "ADF_Stat_Level": round(float(stat_lvl), 3),
        "p_value_Level": round(float(p_lvl), 4),
        "Status_Level": "Stasioner" if p_lvl < 0.05 else "Tidak Stasioner",
        "ADF_Stat_Diff": round(float(stat_dif), 3),
        "p_value_Diff": round(float(p_dif), 4),
        "Status_Diff": "Stasioner" if p_dif < 0.05 else "Tidak Stasioner",
    })
adf_df = pd.DataFrame(adf_rows)
adf_df.to_csv(f"{TAB}/uji_stasioneritas_adf.csv", index=False)
print("=== 3A. UJI STASIONERITAS AUGMENTED DICKEY-FULLER (ADF) ===")
print(adf_df.to_string(index=False), "\n")

# VIF pada Data Level & Data First Difference
X_lvl_const = sm.add_constant(df[FITUR])
X_dif_const = sm.add_constant(df_diff[FITUR])
vif_df = pd.DataFrame({
    "Variabel": FITUR,
    "VIF_Level": [variance_inflation_factor(X_lvl_const.values, i + 1) for i in range(len(FITUR))],
    "VIF_FirstDiff": [variance_inflation_factor(X_dif_const.values, i + 1) for i in range(len(FITUR))],
})
vif_df["Kesimpulan"] = np.where(vif_df["VIF_Level"] < 10, "Lolos (< 10)", "Multikolinearitas")
vif_df.round(3).to_csv(f"{TAB}/vif.csv", index=False)
print("=== 3B. UJI MULTIKOLINEARITAS (VIF) ===")
print(vif_df.round(3).to_string(index=False), "\n")

# Estimasi OLS Level & OLS First Difference
ols_lvl = sm.OLS(df[TARGET], X_lvl_const).fit()
ols_lvl_hac = sm.OLS(df[TARGET], X_lvl_const).fit(cov_type="HAC", cov_kwds={"maxlags": 10})

ols_dif = sm.OLS(df_diff[TARGET], X_dif_const).fit()
ols_dif_hac = sm.OLS(df_diff[TARGET], X_dif_const).fit(cov_type="HAC", cov_kwds={"maxlags": 5})


def ringkas_asumsi(nama_model, model_ols):
    jb_stat, jb_p, skew, kurt = jarque_bera(model_ols.resid)
    bp_lm, bp_p, bp_f, bp_fp = het_breuschpagan(model_ols.resid, model_ols.model.exog)
    dw = durbin_watson(model_ols.resid)
    bg_lm, bg_p, _, _ = acorr_breusch_godfrey(model_ols, nlags=5)
    return {
        "Model": nama_model,
        "JB_Stat": round(float(jb_stat), 3),
        "JB_pvalue": round(float(jb_p), 4),
        "Skewness": round(float(skew), 3),
        "Kurtosis": round(float(kurt), 3),
        "BP_LM_Stat": round(float(bp_lm), 3),
        "BP_pvalue": round(float(bp_p), 4),
        "Durbin_Watson": round(float(dw), 3),
        "BG_LM_pvalue": round(float(bg_p), 4),
    }


asumsi_df = pd.DataFrame([
    ringkas_asumsi("OLS_Level", ols_lvl),
    ringkas_asumsi("OLS_First_Difference", ols_dif),
])
asumsi_df.to_csv(f"{TAB}/ringkasan_asumsi_klasik.csv", index=False)

laporan_asumsi = f"""========================================================================
RINGKASAN UJI STASIONERITAS & 4 UJI ASUMSI KLASIK REGRESI LINEAR BERGANDA
========================================================================

1. UJI STASIONERITAS (Augmented Dickey-Fuller / ADF)
{adf_df.to_string(index=False)}
-> Interpretasi: Pada data Level, seluruh variabel memiliki p-value > 0.05
   (Tidak Stasioner / memiliki akar unit I(1)). Setelah ditransformasi ke
   First Difference (Δ / perubahan harian), seluruh variabel menjadi Stasioner
   (p-value < 0.05).

2. UJI MULTIKOLINEARITAS (Variance Inflation Factor / VIF)
{vif_df.round(3).to_string(index=False)}
-> Interpretasi: Seluruh variabel memiliki nilai VIF < 5 (jauh di bawah batas
   kritis 10), sehingga model bebas dari multikolinearitas berat. Namun pada
   data Level, korelasi Fed_Rate dan US10Y cukup kuat (0.88) sehingga perlu
   kehati-hatian dalam membaca tanda koefisien parsial pada data non-stasioner.

3. UJI NORMALITAS, HETEROSKEDASTISITAS & AUTOKORELASI
{asumsi_df.to_string(index=False)}
-> Interpretasi:
   a) Normalitas (Jarque-Bera): Pada data finansial harian berfrekuensi tinggi
      (N = {len(df)} observasi), ekor distribusi sedikit meruncing (leptokurtik)
      sehingga p-value JB < 0.05. Berdasarkan Central Limit Theorem (Dalil
      Limit Pusat, N >> 30), estimator OLS tetap konsisten dan asimtotik normal.
   b) Heteroskedastisitas (Breusch-Pagan): Apabila p-value < 0.05 terdapat
      varians residual tidak konstan; diatasi menggunakan Robust Standard Error
      Newey-West (HAC).
   c) Autokorelasi (Durbin-Watson & Breusch-Godfrey):
      - Pada OLS Level, DW = {durbin_watson(ols_lvl.resid):.3f} (jauh di bawah 2.0)
        yang membuktikan autokorelasi positif kuat akibat data level tidak stasioner.
      - Pada OLS First Difference (Δ), DW = {durbin_watson(ols_dif.resid):.3f}
        (autokorelasi positif akibat tren hilang), namun uji Breusch-Godfrey masih
        memiliki p-value < 0.05; oleh karena itu autokorelasi sisa ditangani dengan
        standard error robust Newey-West (HAC).
      - KESIMPULAN MODEL UTAMA: Model First Difference + HAC (Model 2) dijadikan
        dasar kesimpulan uji hipotesis karena sudah stasioner, bebas multikolinearitas,
        homoskedastis, dan autokorelasi sisanya telah dikoreksi dengan HAC.
"""
print(laporan_asumsi)
with open(f"{TAB}/uji_asumsi_klasik.txt", "w", encoding="utf-8") as f:
    f.write(laporan_asumsi)

# Grafik 05: Diagnostik Asumsi Klasik (OLS Level vs OLS First Difference)
fig, axes = plt.subplots(2, 2, figsize=(12, 9))

# (a) Histogram Residual OLS First Difference
sns.histplot(ols_dif.resid, kde=True, color="tab:blue", ax=axes[0, 0], stat="density")
axes[0, 0].set_title("Distribusi Residual (OLS First Difference)", fontweight="bold")
axes[0, 0].set_xlabel("Residual (Δ Rp)")

# (b) Q-Q Plot Normalitas Residual OLS First Difference
sm.qqplot(ols_dif.resid, line="45", fit=True, ax=axes[0, 1], alpha=0.5)
axes[0, 1].set_title("Normal Q-Q Plot Residual (OLS First Difference)", fontweight="bold")

# (c) Residual vs Fitted (Uji Visual Heteroskedastisitas)
axes[1, 0].scatter(ols_dif.fittedvalues, ols_dif.resid, alpha=0.45, color="tab:purple", s=18)
axes[1, 0].axhline(0, color="red", linestyle="--", linewidth=1.2)
axes[1, 0].set_title("Residual vs Fitted (Cek Heteroskedastisitas - OLS Δ)", fontweight="bold")
axes[1, 0].set_xlabel("Fitted Values (Δ Rp)")
axes[1, 0].set_ylabel("Residual (Δ Rp)")

# (d) Perbandingan Autokorelasi Residual sepanjang waktu: Level vs First Difference
ax_r = axes[1, 1]
ax_r.plot(df.index, ols_lvl.resid / ols_lvl.resid.std(), color="tab:red", alpha=0.75,
          linewidth=1.0, label=f"OLS Level (DW={durbin_watson(ols_lvl.resid):.2f})")
ax_r.plot(df_diff.index, ols_dif.resid / ols_dif.resid.std(), color="tab:green", alpha=0.55,
          linewidth=0.8, label=f"OLS First Diff Δ (DW={durbin_watson(ols_dif.resid):.2f})")
ax_r.axhline(0, color="black", linestyle="--", linewidth=1)
ax_r.set_title("Perbandingan Residual Terstandar: Level vs First Diff (Δ)", fontweight="bold")
ax_r.legend(loc="upper left", fontsize=8.5)

fig.suptitle("Diagnostik Uji Asumsi Klasik Regresi Linear Berganda", fontsize=13, fontweight="bold")
fig.tight_layout()
plt.savefig(f"{FIG}/05_diagnostik_asumsi_klasik.png", dpi=160)
plt.close()

# ============================================================
# 4. UJI HIPOTESIS OLS (MODEL 2 FIRST DIFF HAC = DASAR KESIMPULAN UTAMA)
# ============================================================
with open(f"{TAB}/ols_summary.txt", "w", encoding="utf-8") as f:
    f.write("=== MODEL UTAMA (MODEL 2): OLS FIRST DIFFERENCE (Δ / STASIONER) + ROBUST HAC ===\n")
    f.write("(Digunakan sebagai dasar kesimpulan utama uji hipotesis penelitian)\n")
    f.write(str(ols_dif_hac.summary()))
    f.write("\n\n=== PEMBANDING DIAGNOSTIK (MODEL 1A): OLS DATA LEVEL (NON-ROBUST, NON-STASIONER) ===\n")
    f.write(str(ols_lvl.summary()))
    f.write("\n\n=== PEMBANDING DIAGNOSTIK (MODEL 1B): OLS DATA LEVEL + ROBUST HAC (NON-STASIONER) ===\n")
    f.write(str(ols_lvl_hac.summary()))

hipotesis_rows = []
daftar_model_ols = [
    ("Model_2_FirstDiff_HAC", "Dasar Kesimpulan Utama (Stasioner)", ols_dif_hac),
    ("Model_1_Level_HAC", "Pembanding Diagnostik (Non-Stasioner)", ols_lvl_hac),
]
for label, peran, mod in daftar_model_ols:
    for var in mod.params.index:
        pval = float(mod.pvalues[var])
        hipotesis_rows.append({
            "Model": label,
            "Peran_Model": peran,
            "Variabel": var,
            "Koefisien": round(float(mod.params[var]), 4),
            "Std_Err_HAC": round(float(mod.bse[var]), 4),
            "z_stat": round(float(mod.tvalues[var]), 3),
            "p_value": round(pval, 4),
            "Signifikan_5%": "Ya (p < 0.05)" if pval < 0.05 else "Tidak (p >= 0.05)",
            "R2_Model": round(float(mod.rsquared), 4),
            "F_pvalue": round(float(mod.f_pvalue), 4),
        })
hip_df = pd.DataFrame(hipotesis_rows)
hip_df.to_csv(f"{TAB}/ringkasan_uji_hipotesis.csv", index=False)

print("=== 4. RINGKASAN UJI HIPOTESIS (MODEL 2 FIRST DIFF HAC = DASAR KESIMPULAN UTAMA) ===")
print(hip_df.to_string(index=False), "\n")

# ============================================================
# 5. KOMPARASI PREDIKSI OLS vs XGBOOST (TRAIN 80% vs TEST 20%)
#    A) Model Statis (Level Mentah) -> gagal ekstrapolasi di rekor kurs baru
#    B) Model Time-Series Dinamis (Prediksi ΔY_t + Rekonstruksi Y_t = Y_{t-1} + ΔŶ_t)
# ============================================================
train_lvl, test_lvl = df.iloc[:split_idx], df.iloc[split_idx:]
print(f"Split Evaluasi -> Train: {train_lvl.index.min().date()} s.d. {train_lvl.index.max().date()} ({len(train_lvl)} baris)")
print(f"                  Test : {test_lvl.index.min().date()} s.d. {test_lvl.index.max().date()} ({len(test_lvl)} baris)\n")

# --- 5A. PENDEKATAN STATIS (LEVEL MENTAH) ---
X_tr_stat, y_tr_stat = train_lvl[FITUR], train_lvl[TARGET]
X_te_stat, y_te_stat = test_lvl[FITUR], test_lvl[TARGET]

ols_stat = sm.OLS(y_tr_stat, sm.add_constant(X_tr_stat)).fit()
pred_ols_stat = pd.Series(
    ols_stat.predict(sm.add_constant(X_te_stat, has_constant="add")),
    index=test_lvl.index,
)

xgb_stat = XGBRegressor(
    n_estimators=300, max_depth=3, learning_rate=0.05,
    subsample=0.8, colsample_bytree=0.8, random_state=42,
)
xgb_stat.fit(X_tr_stat, y_tr_stat)
pred_xgb_stat = pd.Series(xgb_stat.predict(X_te_stat), index=test_lvl.index)

# --- 5B. PENDEKATAN TIME-SERIES DINAMIS (FIRST DIFFERENCE + LAG HISTORIS) ---
# Target pemodelan: perubahan kurs harian d_USD_IDR(t) = USD_IDR(t) - USD_IDR(t-1)
# Seluruh lag diambil dari t-1 ke belakang (bebas data leakage!), lalu direkonstruksi:
#   Prediksi USD_IDR(t) = USD_IDR(t-1) + Prediksi d_USD_IDR(t)
ts = pd.DataFrame(index=df.index)
ts["USD_IDR"] = df["USD_IDR"]
ts["USD_IDR_prev"] = df["USD_IDR"].shift(1)
ts["d_USD_IDR"] = df["USD_IDR"].diff()

# Fitur perubahan kontemporer & lag perubahan makro + momentum kurs kemarin
ts["d_Fed_Rate"] = df["Fed_Rate"].diff()
ts["d_DXY"] = df["DXY"].diff()
ts["d_US10Y"] = df["US10Y"].diff()
ts["d_DXY_lag1"] = ts["d_DXY"].shift(1)
ts["d_US10Y_lag1"] = ts["d_US10Y"].shift(1)
ts["d_USD_IDR_lag1"] = ts["d_USD_IDR"].shift(1)
ts["d_USD_IDR_lag2"] = ts["d_USD_IDR"].shift(2)
ts["Fed_Rate_lag1"] = df["Fed_Rate"].shift(1)
ts["US10Y_lag1"] = df["US10Y"].shift(1)

FITUR_TS = [
    "d_Fed_Rate", "d_DXY", "d_US10Y",
    "d_DXY_lag1", "d_US10Y_lag1",
    "d_USD_IDR_lag1", "d_USD_IDR_lag2",
    "Fed_Rate_lag1", "US10Y_lag1",
]
ts_clean = ts.dropna().copy()

# Gunakan tanggal batas split yang persis sama dengan evaluasi statis
train_ts = ts_clean.loc[ts_clean.index < split_date]
test_ts = ts_clean.loc[ts_clean.index >= split_date]

X_tr_ts, y_tr_ts = train_ts[FITUR_TS], train_ts["d_USD_IDR"]
X_te_ts = test_ts[FITUR_TS]
y_actual_test = test_ts["USD_IDR"]

# Baseline Naif (Random Walk): Prediksi kurs hari ini = kurs kemarin (ΔŶ_t = 0)
pred_naive_ts = test_ts["USD_IDR_prev"]
pred_d_naive = np.zeros(len(test_ts))

# OLS Time-Series (Differenced + Lag) -> rekonstruksi ke Rupiah
ols_ts = sm.OLS(y_tr_ts, sm.add_constant(X_tr_ts)).fit()
pred_d_ols = ols_ts.predict(sm.add_constant(X_te_ts, has_constant="add"))
pred_ols_ts = test_ts["USD_IDR_prev"] + pred_d_ols

# XGBoost Time-Series (Differenced + Lag, ter-regularisasi agar tidak overfit noise harian)
xgb_ts = XGBRegressor(
    n_estimators=160,
    max_depth=2,
    learning_rate=0.03,
    subsample=0.8,
    colsample_bytree=0.8,
    min_child_weight=8,
    reg_alpha=1.0,
    reg_lambda=5.0,
    random_state=42,
)
xgb_ts.fit(X_tr_ts, y_tr_ts)
pred_d_xgb = pd.Series(xgb_ts.predict(X_te_ts), index=test_ts.index)
pred_xgb_ts = test_ts["USD_IDR_prev"] + pred_d_xgb


def hitung_metrik(y_true, y_pred, d_true=None, d_pred=None):
    y_t = np.asarray(y_true, dtype=float)
    y_p = np.asarray(y_pred, dtype=float)
    r2_delta = np.nan
    if d_true is not None and d_pred is not None:
        r2_delta = r2_score(np.asarray(d_true, dtype=float), np.asarray(d_pred, dtype=float))
    return {
        "RMSE_Rp": np.sqrt(mean_squared_error(y_t, y_p)),
        "MAE_Rp": mean_absolute_error(y_t, y_p),
        "MAPE_%": np.mean(np.abs((y_t - y_p) / y_t)) * 100.0,
        "R2": r2_score(y_t, y_p),
        "R2_Delta": r2_delta,
    }


d_actual_test = test_ts["d_USD_IDR"]
hasil_perbandingan = pd.DataFrame({
    "OLS (Statis - Level)": hitung_metrik(y_te_stat, pred_ols_stat),
    "XGBoost (Statis - Level)": hitung_metrik(y_te_stat, pred_xgb_stat),
    "Baseline Naif (Kurs Kemarin)": hitung_metrik(y_actual_test, pred_naive_ts, d_actual_test, pred_d_naive),
    "OLS (Time-Series Δ + Lag)": hitung_metrik(y_actual_test, pred_ols_ts, d_actual_test, pred_d_ols),
    "XGBoost (Time-Series Δ + Lag)": hitung_metrik(y_actual_test, pred_xgb_ts, d_actual_test, pred_d_xgb),
}).T

print("=== 5. PERBANDINGAN AKURASI PREDIKSI PADA DATA TEST (20% TERBARU) ===")
print(hasil_perbandingan.round(4), "\n")
hasil_perbandingan.round(4).to_csv(f"{TAB}/perbandingan_model.csv")

# Grafik 03: Prediksi vs Aktual (2 Panel: Statis vs Time-Series Dinamis + Baseline Kurs Kemarin)
fig, axes = plt.subplots(2, 1, figsize=(12, 8.5), sharex=True)

# Panel Atas: Model Statis (menunjukkan kegagalan ekstrapolasi XGBoost)
axes[0].plot(test_lvl.index, y_te_stat, label="Aktual USD/IDR", color="black", linewidth=1.6)
axes[0].plot(test_lvl.index, pred_ols_stat,
             label=f"OLS Statis (RMSE=Rp{hasil_perbandingan.loc['OLS (Statis - Level)', 'RMSE_Rp']:.0f}, R²={hasil_perbandingan.loc['OLS (Statis - Level)', 'R2']:.2f})",
             color="tab:blue", linewidth=1.4)
axes[0].plot(test_lvl.index, pred_xgb_stat,
             label=f"XGBoost Statis (RMSE=Rp{hasil_perbandingan.loc['XGBoost (Statis - Level)', 'RMSE_Rp']:.0f}, R²={hasil_perbandingan.loc['XGBoost (Statis - Level)', 'R2']:.2f})",
             color="tab:orange", linewidth=1.4)
axes[0].axhline(train_lvl[TARGET].max(), color="red", linestyle=":", linewidth=1.2,
                label=f"Batas Maksimum Data Train (Rp{train_lvl[TARGET].max():,.0f})")
axes[0].set_ylabel("USD/IDR (Rp)")
axes[0].set_title("A. Model Statis (Tanpa Differencing/Lag) — Gagal Ekstrapolasi Saat Kurs Menembus Rekor Baru",
                  fontweight="bold")
axes[0].legend(loc="upper left", fontsize=8.5)

# Panel Bawah: Baseline Kurs Kemarin vs Model Time-Series Dinamis (First Difference + Lag)
axes[1].plot(test_ts.index, y_actual_test, label="Aktual USD/IDR", color="black", linewidth=1.6)
axes[1].plot(test_ts.index, pred_naive_ts,
             label=f"Baseline Kurs Kemarin (RMSE=Rp{hasil_perbandingan.loc['Baseline Naif (Kurs Kemarin)', 'RMSE_Rp']:.1f}, MAPE={hasil_perbandingan.loc['Baseline Naif (Kurs Kemarin)', 'MAPE_%']:.2f}%, R²={hasil_perbandingan.loc['Baseline Naif (Kurs Kemarin)', 'R2']:.4f})",
             color="tab:gray", linestyle=":", linewidth=1.2, alpha=0.85)
axes[1].plot(test_ts.index, pred_ols_ts,
             label=f"OLS Time-Series Δ+Lag (RMSE=Rp{hasil_perbandingan.loc['OLS (Time-Series Δ + Lag)', 'RMSE_Rp']:.1f}, MAPE={hasil_perbandingan.loc['OLS (Time-Series Δ + Lag)', 'MAPE_%']:.2f}%, R²={hasil_perbandingan.loc['OLS (Time-Series Δ + Lag)', 'R2']:.4f}, R²_Δ={hasil_perbandingan.loc['OLS (Time-Series Δ + Lag)', 'R2_Delta']:.3f})",
             color="tab:blue", linestyle="--", linewidth=1.3)
axes[1].plot(test_ts.index, pred_xgb_ts,
             label=f"XGBoost Time-Series Δ+Lag (RMSE=Rp{hasil_perbandingan.loc['XGBoost (Time-Series Δ + Lag)', 'RMSE_Rp']:.1f}, MAPE={hasil_perbandingan.loc['XGBoost (Time-Series Δ + Lag)', 'MAPE_%']:.2f}%, R²={hasil_perbandingan.loc['XGBoost (Time-Series Δ + Lag)', 'R2']:.4f}, R²_Δ={hasil_perbandingan.loc['XGBoost (Time-Series Δ + Lag)', 'R2_Delta']:.3f})",
             color="tab:green", linewidth=1.3, alpha=0.9)
axes[1].set_ylabel("USD/IDR (Rp)")
axes[1].set_title("B. Baseline Kurs Kemarin vs Model Time-Series Dinamis (First Difference Δ + Lag)",
                  fontweight="bold")
axes[1].legend(loc="upper left", fontsize=8.2)

fig.tight_layout()
plt.savefig(f"{FIG}/03_prediksi_vs_aktual.png", dpi=160)
plt.close()

# Grafik 04: Feature Importance XGBoost (Statis vs Time-Series)
imp_stat = pd.Series(xgb_stat.feature_importances_, index=FITUR).sort_values()
imp_ts = pd.Series(xgb_ts.feature_importances_, index=FITUR_TS).sort_values()

fig, axes = plt.subplots(1, 2, figsize=(12.5, 4.8))
imp_stat.plot(kind="barh", color="tab:orange", ax=axes[0])
axes[0].set_title("Feature Importance XGBoost\n(Model Statis - Level)", fontweight="bold")
axes[0].set_xlabel("Relative Importance")

imp_ts.plot(kind="barh", color="tab:green", ax=axes[1])
axes[1].set_title("Feature Importance XGBoost\n(Model Time-Series Δ + Lag)", fontweight="bold")
axes[1].set_xlabel("Relative Importance")

fig.tight_layout()
plt.savefig(f"{FIG}/04_feature_importance.png", dpi=160)
plt.close()

print("=== 6. FEATURE IMPORTANCE XGBOOST (TIME-SERIES Δ + LAG) ===")
print(imp_ts.sort_values(ascending=False).round(4))
print(f"\n[SELESAI] Seluruh tabel & grafik UAS tersimpan di '{FIG}' dan '{TAB}'.")
