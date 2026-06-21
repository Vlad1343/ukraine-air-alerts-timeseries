import pandas as pd

# Reporting coverage collapses after Oct 2025 (counts crater and a third of days
# go missing), so analysis is restricted to the consistently-reported range.
COVERAGE_CUTOFF = pd.Timestamp("2025-11-01", tz="UTC")


def clean_alerts(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean the air raid alerts dataset for oblast-level analysis.

    Steps:
    - Keep only oblast-level alerts
    - Remove rows with missing timestamps
    - Remove rows with invalid intervals
    - Add duration_minutes column

    Parameters
    ----------
    df : pd.DataFrame
        Raw alerts dataframe.

    Returns
    -------
    pd.DataFrame
        Cleaned dataframe ready for analysis.
    """
    df = df.copy()

    # Keep only oblast-level alerts
    df = df[df["level"] == "oblast"]

    # Remove rows with missing timestamps
    df = df.dropna(subset=["started_at", "finished_at"])

    # Remove invalid intervals
    df = df[df["finished_at"] >= df["started_at"]]

    # Remove duplicated alert intervals
    df = df.drop_duplicates(subset=["oblast", "started_at", "finished_at"])

    # Restrict to the range with consistent reporting coverage
    df = df[df["started_at"] < COVERAGE_CUTOFF]

    # Duration in minutes
    df["duration_minutes"] = (
        df["finished_at"] - df["started_at"]
    ).dt.total_seconds() / 60

    return df.reset_index(drop=True)
