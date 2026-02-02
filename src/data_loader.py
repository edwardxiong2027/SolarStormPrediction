"""
Data loading and preprocessing for Solar Storm Prediction Research
Author: Edward Xiong
Diamond Bar High School
"""

import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime
import re

DATA_DIR = Path(__file__).parent.parent / "data"


def load_sunspot_monthly():
    """Load SIDC monthly sunspot data (1749-present)"""
    df = pd.read_csv(
        DATA_DIR / "sunspot_monthly.csv",
        sep=";",
        header=None,
        names=["year", "month", "decimal_year", "ssn", "ssn_error", "n_obs", "provisional"],
    )
    df["date"] = pd.to_datetime(df[["year", "month"]].assign(day=1))
    df["ssn"] = df["ssn"].replace(-1, np.nan)
    return df


def load_sunspot_daily():
    """Load SIDC daily sunspot data (1818-present)"""
    df = pd.read_csv(
        DATA_DIR / "sunspot_daily.csv",
        sep=";",
        header=None,
        names=["year", "month", "day", "decimal_year", "ssn", "ssn_error", "n_obs", "provisional"],
    )
    df["date"] = pd.to_datetime(df[["year", "month", "day"]], errors="coerce")
    df["ssn"] = df["ssn"].replace(-1, np.nan)
    return df


def parse_flare_line(line):
    """Parse a single line from GOES XRS flare report"""
    line = line.strip()
    if not line or len(line) < 40:
        return None

    try:
        # Format: XXXXXYYMMDD where XXXXX is satellite ID (31777 for GOES)
        # YYMMDD is date
        date_str = line[0:11].replace(" ", "")
        if len(date_str) < 11:
            return None

        # Satellite ID is first 5 chars, then YYMMDD
        year_2digit = int(date_str[5:7])
        month = int(date_str[7:9])
        day = int(date_str[9:11])

        # Convert 2-digit year
        year = 1900 + year_2digit if year_2digit >= 75 else 2000 + year_2digit

        # Validate date
        if month < 1 or month > 12 or day < 1 or day > 31:
            return None

        # Extract flare class - look for B, C, M, or X followed by space and digits
        class_match = re.search(r'\s([BCMX])\s+(\d+)', line)
        if not class_match:
            return None

        flare_class = class_match.group(1)
        flare_intensity = int(class_match.group(2))

        # Skip B-class (too weak)
        if flare_class == "B":
            return None

        return {
            "year": year,
            "month": month,
            "day": day,
            "class": flare_class,
            "intensity": flare_intensity,
        }
    except (ValueError, IndexError):
        return None


def load_solar_flares():
    """Load and parse GOES XRS solar flare data (1975-2017)"""
    flare_file = DATA_DIR / "all_flares_1975_2017.txt"

    records = []
    with open(flare_file, "r") as f:
        for line in f:
            parsed = parse_flare_line(line)
            if parsed:
                records.append(parsed)

    df = pd.DataFrame(records)
    df["date"] = pd.to_datetime(df[["year", "month", "day"]], errors="coerce")
    df = df.dropna(subset=["date"])

    # Create numeric class (C=1, M=2, X=3)
    class_map = {"C": 1, "M": 2, "X": 3}
    df["class_numeric"] = df["class"].map(class_map)

    # Create log-scale intensity (C1=1, M1=10, X1=100)
    df["log_intensity"] = df["class_numeric"] * 10 ** (df["class_numeric"] - 1) * df["intensity"] / 10

    return df


def create_monthly_flare_summary(flares_df):
    """Aggregate flares to monthly counts by class"""
    flares_df = flares_df.copy()
    flares_df["year_month"] = flares_df["date"].dt.to_period("M")

    monthly = flares_df.groupby("year_month").agg(
        total_flares=("class", "count"),
        c_flares=("class", lambda x: (x == "C").sum()),
        m_flares=("class", lambda x: (x == "M").sum()),
        x_flares=("class", lambda x: (x == "X").sum()),
        max_intensity=("log_intensity", "max"),
        mean_intensity=("log_intensity", "mean"),
    ).reset_index()

    monthly["date"] = monthly["year_month"].dt.to_timestamp()
    return monthly


def merge_sunspot_flare_data():
    """Merge monthly sunspot and flare data"""
    sunspots = load_sunspot_monthly()
    flares = load_solar_flares()
    flare_monthly = create_monthly_flare_summary(flares)

    # Merge on date
    merged = sunspots.merge(
        flare_monthly[["date", "total_flares", "c_flares", "m_flares", "x_flares",
                       "max_intensity", "mean_intensity"]],
        on="date",
        how="left"
    )

    # Fill NaN flare counts with 0 for dates before flare data
    flare_cols = ["total_flares", "c_flares", "m_flares", "x_flares"]
    merged[flare_cols] = merged[flare_cols].fillna(0)

    return merged


if __name__ == "__main__":
    print("Loading sunspot monthly data...")
    ssn = load_sunspot_monthly()
    print(f"  Loaded {len(ssn)} months from {ssn['date'].min()} to {ssn['date'].max()}")

    print("\nLoading solar flare data...")
    flares = load_solar_flares()
    print(f"  Loaded {len(flares)} flare events")
    print(f"  C-class: {(flares['class'] == 'C').sum()}")
    print(f"  M-class: {(flares['class'] == 'M').sum()}")
    print(f"  X-class: {(flares['class'] == 'X').sum()}")

    print("\nMerging datasets...")
    merged = merge_sunspot_flare_data()
    print(f"  Merged dataset: {len(merged)} months")
