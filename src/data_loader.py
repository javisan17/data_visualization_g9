"""Fast dataset loading and shared filtering utilities for the Shiny app."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Iterable
import pandas as pd

from src.constants import SEASON_MONTHS
from src.prepare_data import CURATED_DATA_DIR, prepare_datasets


@lru_cache(maxsize=1)
def load_datasets() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Load preprocessed Parquet tables into memory once per worker process."""
    flights_path = CURATED_DATA_DIR / "hflights_clean.parquet"
    airports_path = CURATED_DATA_DIR / "airports_clean.parquet"

    if not flights_path.exists() or not airports_path.exists():
        prepare_datasets()

    flights = pd.read_parquet(flights_path)
    airports = pd.read_parquet(airports_path)
    return flights, airports


def filter_flights(
    df: pd.DataFrame,
    origin: str = "ALL",
    carriers: Iterable[str] | None = None,
    seasons: Iterable[str] | None = None,
    selected_month: int | None = None,
    apply_month_focus: bool = False,
) -> pd.DataFrame:
    """Apply global synchronized filters cleanly without mutating the source dataframe."""
    mask = pd.Series(True, index=df.index)

    if origin and origin != "ALL":
        mask &= df["Origin"] == origin

    if carriers is not None:
        carrier_list = list(carriers)
        if len(carrier_list) == 0:
            return df.iloc[0:0]
        if len(carrier_list) < 15:
            mask &= df["UniqueCarrier"].isin(carrier_list)

    if seasons is not None:
        season_list = list(seasons)
        if len(season_list) == 0:
            return df.iloc[0:0]
        if len(season_list) < 4:
            allowed_months = [m for s in season_list for m in SEASON_MONTHS.get(s, [])]
            mask &= df["Month"].isin(allowed_months)

    if apply_month_focus and selected_month is not None:
        mask &= df["Month"] == int(selected_month)

    return df.loc[mask]


def build_calendar_skeleton(months: Iterable[int] | None = None) -> pd.DataFrame:
    """Return all calendar dates of 2011 (including zero-flight days after filtering)."""
    dates = pd.date_range("2011-01-01", "2011-12-31", freq="D")
    cal = pd.DataFrame({"Date": dates})
    cal["Month"] = cal["Date"].dt.month.astype("int16")
    cal["DayofMonth"] = cal["Date"].dt.day.astype("int16")
    cal["DayOfWeek"] = (cal["Date"].dt.day_of_week + 1).astype("int16")  # 1=Mon..7=Sun
    cal["DayOfYear"] = cal["Date"].dt.day_of_year.astype("int16")
    cal["WeekIndex"] = ((cal["DayOfYear"] - 1 + 5) // 7).astype("int8")

    if months is not None:
        month_set = set(months)
        cal = cal[cal["Month"].isin(month_set)].reset_index(drop=True)

    return cal
