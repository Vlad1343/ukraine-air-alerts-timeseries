import pandas as pd

KYIV = "Europe/Kyiv"


def daily_alert_counts(df: pd.DataFrame) -> pd.DataFrame:
    """
    Aggregate alerts into a continuous daily count series in Kyiv local dates.

    One row per calendar day between the first and last alert. Days with no
    alerts are filled with 0 so the series has no gaps (required for a time
    series and for the forecast baselines).

    Returns
    -------
    pd.DataFrame
        Columns: date, total_alerts.
    """
    local_date = df["started_at"].dt.tz_convert(KYIV).dt.date
    daily = (
        local_date.value_counts()
        .sort_index()
        .rename_axis("date")
        .reset_index(name="total_alerts")
    )
    daily["date"] = pd.to_datetime(daily["date"])

    full_range = pd.date_range(daily["date"].min(), daily["date"].max(), freq="D")
    daily = (
        daily.set_index("date")
        .reindex(full_range, fill_value=0)
        .rename_axis("date")
        .reset_index()
    )
    return daily


def train_test_split(daily: pd.DataFrame, test_days: int = 60):
    """
    Split a daily series into train and test by time order (no shuffling).

    The last ``test_days`` days are held out as the test set.
    """
    cutoff = daily["date"].max() - pd.Timedelta(days=test_days)
    train = daily[daily["date"] <= cutoff].reset_index(drop=True)
    test = daily[daily["date"] > cutoff].reset_index(drop=True)
    return train, test
