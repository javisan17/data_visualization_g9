"""Preprocess raw CSV datasets into compact, typed Parquet files for fast Shiny startup.

Run from proyecto/:
    uv run python -m src.prepare_data
"""

from __future__ import annotations

from pathlib import Path
import numpy as np
import pandas as pd

from src.constants import CARRIER_NAMES, MONTH_TO_SEASON

PROJECT_DIR = Path(__file__).resolve().parent.parent
RAW_DATA_DIR = PROJECT_DIR / "data" / "raw"
CURATED_DATA_DIR = PROJECT_DIR / "data" / "curated"


def prepare_datasets(
    raw_dir: Path = RAW_DATA_DIR,
    out_dir: Path = CURATED_DATA_DIR,
) -> tuple[Path, Path]:
    """Clean hflights.csv and world_airports.csv and save optimized Parquet files."""
    flights_csv = raw_dir / "hflights.csv"
    airports_csv = raw_dir / "world_airports.csv"

    if not flights_csv.exists() or not airports_csv.exists():
        raise FileNotFoundError(
            f"Raw CSV files not found in {raw_dir}. Expected hflights.csv and world_airports.csv."
        )

    out_dir.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(flights_csv)
    ap = pd.read_csv(airports_csv)

    # Derived temporal attributes
    df["Date"] = pd.to_datetime(
        dict(year=df["Year"], month=df["Month"], day=df["DayofMonth"])
    )
    df["Season"] = df["Month"].map(MONTH_TO_SEASON)
    df["DayOfYear"] = df["Date"].dt.day_of_year.astype("int16")

    # Calendar week index aligned monotonically across 2011 (Mon=1..Sun=7)
    # 2011-01-01 was Saturday (DayOfWeek=6, offset=5 days from Monday)
    # WeekIndex 0..52 places every 2011 date cleanly in a single calendar grid without ISO-year wrap artifacts.
    df["WeekIndex"] = ((df["DayOfYear"] - 1 + 5) // 7).astype("int8")

    # Parse HHMM safely (1.0..2400.0 -> 0..23; 2400 -> 0)
    dep_hour = np.floor(df["DepTime"] / 100.0) % 24
    df["DepHour"] = dep_hour.astype("Int8")

    arr_hour = np.floor(df["ArrTime"] / 100.0) % 24
    df["ArrHour"] = arr_hour.astype("Int8")

    # Readable carrier name
    df["CarrierName"] = df["UniqueCarrier"].map(CARRIER_NAMES).fillna(df["UniqueCarrier"])

    # Clean CancellationCode
    df["CancellationCode"] = df["CancellationCode"].fillna("")

    # Compact numeric dtypes for fast I/O and low memory footprint
    int16_cols = ["Year", "Month", "DayofMonth", "DayOfWeek", "FlightNum", "Distance"]
    for col in int16_cols:
        df[col] = df[col].astype("int16")

    for col in ["Cancelled", "Diverted"]:
        df[col] = df[col].astype("int8")

    float32_cols = [
        "DepTime", "ArrTime", "ActualElapsedTime", "AirTime",
        "ArrDelay", "DepDelay", "TaxiIn", "TaxiOut",
    ]
    for col in float32_cols:
        df[col] = df[col].astype("float32")

    # Keep only the 118 matched airports (2 origins + 116 destinations) for compact deployment
    used_codes = set(df["Origin"].unique()) | set(df["Dest"].unique())
    ap_clean = (
        ap[ap["IATA_CODE"].isin(used_codes)]
        .drop_duplicates(subset=["IATA_CODE"])
        .copy()
        .reset_index(drop=True)
    )
    ap_clean["IsCONUS"] = ~(
        (ap_clean["LATITUDE"] < 24.0)
        | (ap_clean["LATITUDE"] > 50.0)
        | (ap_clean["LONGITUDE"] < -125.0)
        | (ap_clean["LONGITUDE"] > -65.0)
    )

    flights_out = out_dir / "hflights_clean.parquet"
    airports_out = out_dir / "airports_clean.parquet"

    df.to_parquet(flights_out, index=False, compression="zstd")
    ap_clean.to_parquet(airports_out, index=False, compression="zstd")

    print(
        f"Saved {flights_out.name}: {len(df):,} rows, {flights_out.stat().st_size / 1e6:.2f} MB"
    )
    print(
        f"Saved {airports_out.name}: {len(ap_clean):,} rows, {airports_out.stat().st_size / 1e3:.1f} KB"
    )
    return flights_out, airports_out


if __name__ == "__main__":
    prepare_datasets()
