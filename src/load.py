from pathlib import Path
import pandas as pd


def load_alerts(csv_path: str | Path) -> pd.DataFrame:
    """
    Load the official air raid alerts dataset.

    Parameters
    ----------
    csv_path : str | Path
        Path to the official CSV file.

    Returns
    -------
    pd.DataFrame
        Raw dataset with parsed timestamps.
    """
    df = pd.read_csv(csv_path)
    df["started_at"] = pd.to_datetime(df["started_at"], utc=True)
    df["finished_at"] = pd.to_datetime(df["finished_at"], utc=True)
    return df
