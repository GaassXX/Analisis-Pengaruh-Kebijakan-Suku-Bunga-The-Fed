import io
import os
import sys
from pathlib import Path
import requests
import pandas as pd
import yfinance as yf

START = "2021-01-01"
END = "2026-12-18"
HEADERS = {"User-Agent": "Mozilla/5.0"}

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROC = ROOT / "data" / "processed"
RAW.mkdir(parents=True, exist_ok=True)
PROC.mkdir(parents=True, exist_ok=True)


def scrape_fred(series_id, out_file):
    url = (
        "https://fred.stlouisfed.org/graph/fredgraph.csv"
        f"?id={series_id}&cosd={START}&coed={END}"
    )
    r = requests.get(url, headers=HEADERS, timeout=30)
    r.raise_for_status()
    df = pd.read_csv(io.StringIO(r.text))
    df.to_csv(RAW / out_file, index=False)
    print(f"[OK] {out_file}: {len(df)} baris")


def scrape_yahoo(ticker, out_file):
    df = yf.download(
        ticker, start=START, end="2026-12-19",
        auto_adjust=False, progress=False,
    )
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    df[["Close"]].to_csv(RAW / out_file)
    print(f"[OK] {out_file}: {len(df)} baris")


def run_scraping():
    scrape_fred("DFF", "fed_rate_raw.csv")
    scrape_fred("DGS10", "us10y_raw.csv")
    scrape_yahoo("DX-Y.NYB", "dxy_raw.csv")
    scrape_yahoo("USDIDR=X", "usdidr_raw.csv")


def load_clean(file, date_col, value_col, new_name):
    df = pd.read_csv(RAW / file)
    df = df.rename(columns={date_col: "Date", value_col: new_name})
    df = df[["Date", new_name]].copy()
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    df[new_name] = (
        df[new_name].astype(str)
        .str.replace("%", "", regex=False)
        .str.replace(",", "", regex=False)
    )
    df[new_name] = pd.to_numeric(df[new_name], errors="coerce")
    return df.dropna(subset=["Date"]).drop_duplicates("Date")


def clean_bad_ticks(series, window=31, threshold=0.017):
    """
    Membersihkan bad tick / kuotasi harian anomali dari Yahoo Finance (USDIDR=X).
    Titik dianggap glitch apabila melonjak > 1.7% secara mendadak dari harga
    valid terakhir sekaligus menyimpang > 1.7% dari median lokal 31 hari,
    lalu diisi dengan interpolasi linear.
    """
    s = series.copy().astype(float)
    med = s.rolling(window=window, center=True, min_periods=7).median()
    vals = s.to_numpy(dtype=float, copy=True)
    meds = med.to_numpy(dtype=float, copy=True)

    last_valid = vals[0]
    n_glitch = 0
    for i in range(1, len(vals)):
        if pd.isna(vals[i]):
            continue
        jump = abs(vals[i] - last_valid) / last_valid
        dev = abs(vals[i] - meds[i]) / meds[i]
        if jump > threshold and dev > threshold:
            vals[i] = float("nan")
            n_glitch += 1
        else:
            last_valid = vals[i]

    cleaned = pd.Series(vals, index=s.index, name=s.name)
    cleaned = cleaned.interpolate(method="linear").ffill().bfill()
    print(f"[INFO] Pembersihan outlier/glitch {s.name}: {n_glitch} hari anomali dikoreksi.")
    return cleaned


def run_cleaning():
    fed = load_clean("fed_rate_raw.csv", "observation_date", "DFF", "Fed_Rate")
    us10 = load_clean("us10y_raw.csv", "observation_date", "DGS10", "US10Y")
    dxy = load_clean("dxy_raw.csv", "Date", "Close", "DXY")
    idr = load_clean("usdidr_raw.csv", "Date", "Close", "USD_IDR")

    df = idr.merge(dxy, on="Date", how="left")
    df = df.merge(us10, on="Date", how="left")
    df = df.merge(fed, on="Date", how="left")
    df = df.sort_values("Date").set_index("Date")

    df = df.ffill().dropna()
    df = df.loc[START:END]
    df["USD_IDR"] = clean_bad_ticks(df["USD_IDR"], window=31, threshold=0.017)

    df.to_csv(PROC / "dataset_final_clean.csv")
    print(f"[OK] dataset_final_clean.csv: {len(df)} baris")
    print(df.describe().round(2))
    print("\nCek data kosong:\n", df.isna().sum())


if __name__ == "__main__":
    raw_files = ["fed_rate_raw.csv", "us10y_raw.csv", "dxy_raw.csv", "usdidr_raw.csv"]
    clean_only = "--clean-only" in sys.argv
    if not clean_only or not all(os.path.exists(RAW / f) for f in raw_files):
        run_scraping()
    run_cleaning()