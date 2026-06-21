import pandas as pd


def add_time_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Add temporal features derived from started_at, in Kyiv local time.

    Timestamps are stored in UTC; for a Ukraine analysis the time-of-day and
    weekday must be read in Kyiv local time (Europe/Kyiv, DST handled), or every
    hour is off by ~2.
    """
    df = df.copy()
    local = df["started_at"].dt.tz_convert("Europe/Kyiv")
    df["year"] = local.dt.year
    df["month"] = local.dt.month
    df["weekday"] = local.dt.day_name()
    df["hour_started"] = local.dt.hour
    return df
