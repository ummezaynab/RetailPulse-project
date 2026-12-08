"""Feature engineering for ML models."""
import pandas as pd
import numpy as np

def build_features(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df = df.sort_values("date").reset_index(drop=True)
    df = df.set_index("date")

    # Calendar features
    df["day_of_week"] = df.index.dayofweek
    df["day_of_month"] = df.index.day
    df["month"] = df.index.month
    df["quarter"] = df.index.quarter
    df["week_of_year"] = df.index.isocalendar().week.astype(int)
    df["is_weekend"] = (df.index.dayofweek >= 5).astype(int)

    # Lag features
    for lag in [1, 7, 14, 30]:
        df[f"lag_{lag}"] = df["units_sold"].shift(lag)

    # Rolling features
    for w in [7, 14, 30]:
        df[f"roll_mean_{w}"] = df["units_sold"].shift(1).rolling(w).mean()
        df[f"roll_std_{w}"] = df["units_sold"].shift(1).rolling(w).std()

    # Trend feature
    df["trend"] = np.arange(len(df))

    df = df.reset_index()
    return df