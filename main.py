"""
Reproduce the full analysis end to end.

Run with:  python main.py
Regenerates every figure in figures/ and prints the data audit and the
forecast scores. All analysis logic lives in src/.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from src.load import load_alerts
from src.clean import clean_alerts
from src.features import add_time_features
from src.aggregate import daily_alert_counts, train_test_split
from src.forecast import (
    historical_mean_forecast,
    naive_forecast,
    rolling_forecast,
    score_baselines,
)
from src import plots

DATA = "data/official_alerts.csv"
FIG = Path("figures")
FIG.mkdir(exist_ok=True)


def save(fig, name):
    fig.savefig(FIG / name, dpi=150)
    plt.close(fig)


def main():
    raw = load_alerts(DATA)
    df = add_time_features(clean_alerts(raw))

    print("=" * 60)
    print("DATA AUDIT")
    print("=" * 60)
    print(f"Raw rows (all levels):      {len(raw):,}")
    print(f"Analysis-ready rows:        {len(df):,}")
    print(f"Date range:                 {df['started_at'].min().date()} "
          f"to {df['started_at'].max().date()}")
    print(f"Oblasts:                    {df['oblast'].nunique()}")
    print(f"Duplicate rows remaining:   "
          f"{df.duplicated(['oblast', 'started_at', 'finished_at']).sum()}")
    print(f"Median alert duration:      {df['duration_minutes'].median():.1f} min")
    print()

    daily = daily_alert_counts(df)

    # Descriptive figures
    save(plots.plot_daily(daily), "total_alerts_per_day.png")
    save(plots.plot_rolling(daily), "daily_alerts_rolling7d.png")
    save(plots.plot_top_oblasts(df), "top10_oblasts_alerts.png")
    save(plots.plot_hours(df), "hour_started_kyiv_hist.png")
    save(plots.plot_duration(df), "duration_hist_capped_300.png")

    top3 = df.groupby("oblast").size().sort_values(ascending=False).head(3)
    print("Top 3 oblasts by alerts:", ", ".join(top3.index))
    print()

    # Forecast
    train, test = train_test_split(daily, test_days=60)
    preds = {
        "historical_mean": historical_mean_forecast(train, test),
        "naive": naive_forecast(daily, test),
        "rolling_7d": rolling_forecast(daily, test),
    }
    save(plots.plot_forecast(test, preds), "test_actual_vs_baselines.png")
    scores = score_baselines(test, preds)

    print("=" * 60)
    print("FORECAST: actual vs baselines (last 60 days held out)")
    print("=" * 60)
    print(f"Train mean/day: {train['total_alerts'].mean():.1f}  |  "
          f"Test mean/day: {test['total_alerts'].mean():.1f}  |  "
          f"Test std: {test['total_alerts'].std():.1f}")
    print(scores.to_string(index=False))
    print()
    print("The best model's RMSE is about equal to the test set's own standard")
    print("deviation, so it is no better than a flat line at the right level.")
    print("The baselines track the average but predict none of the spikes.")
    print()
    print("Figures written to figures/.")


if __name__ == "__main__":
    main()
