"""
Plotting functions. Each builds and returns a matplotlib Figure, so the same
code serves both the reproducible script (which saves it) and the notebook
(which displays it inline).
"""
import matplotlib.pyplot as plt
import pandas as pd


def plot_daily(daily: pd.DataFrame):
    fig, ax = plt.subplots(figsize=(14, 6))
    ax.plot(daily["date"], daily["total_alerts"], linewidth=0.8)
    ax.set_title("Total Air Raid Alerts per Day Across Ukraine")
    ax.set_xlabel("Date")
    ax.set_ylabel("Number of alerts per day")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    return fig


def plot_rolling(daily: pd.DataFrame, window: int = 7):
    series = daily["total_alerts"].rolling(window, min_periods=1).mean()
    fig, ax = plt.subplots(figsize=(14, 6))
    ax.plot(daily["date"], daily["total_alerts"], linewidth=0.7, alpha=0.5,
            label="Daily total alerts")
    ax.plot(daily["date"], series, linewidth=2, label=f"{window}-day rolling mean")
    ax.set_title(f"Air Raid Alerts in Ukraine: Daily Total with {window}-day Rolling Mean")
    ax.set_xlabel("Date")
    ax.set_ylabel("Number of alerts")
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    return fig


def plot_top_oblasts(df: pd.DataFrame, n: int = 10):
    top = df.groupby("oblast").size().sort_values(ascending=False).head(n)
    fig, ax = plt.subplots(figsize=(12, 6))
    top.sort_values().plot(kind="barh", ax=ax)
    ax.set_title(f"Top {n} Oblasts by Total Air Raid Alerts")
    ax.set_xlabel("Number of alerts")
    ax.set_ylabel("Oblast")
    fig.tight_layout()
    return fig


def plot_hours(df: pd.DataFrame):
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.hist(df["hour_started"], bins=24, range=(0, 24), edgecolor="black")
    ax.set_title("Distribution of Air Raid Alert Start Hours (Kyiv local time)")
    ax.set_xlabel("Hour of day (Kyiv time, 0-23)")
    ax.set_ylabel("Number of alerts")
    ax.set_xticks(range(0, 24))
    fig.tight_layout()
    return fig


def plot_duration(df: pd.DataFrame, cap: int = 300):
    normal = df[df["duration_minutes"] <= cap]
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.hist(normal["duration_minutes"], bins=60, edgecolor="black")
    ax.set_title(f"Air Raid Alert Durations (0-{cap} minutes)")
    ax.set_xlabel("Duration (minutes)")
    ax.set_ylabel("Number of alerts")
    fig.tight_layout()
    return fig


def plot_forecast(test: pd.DataFrame, predictions: dict):
    y = test.set_index("date")["total_alerts"]
    fig, ax = plt.subplots(figsize=(14, 6))
    ax.plot(y.index, y.values, label="Actual", linewidth=2)
    for name, pred in predictions.items():
        ax.plot(pred.index, pred.reindex(y.index).values, "--", label=name)
    ax.set_title("Air Raid Alerts, 60-day Test Period: Actual vs Baselines")
    ax.set_xlabel("Date")
    ax.set_ylabel("Daily alerts")
    ax.legend()
    fig.tight_layout()
    return fig
