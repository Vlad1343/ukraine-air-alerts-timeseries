"""
Deliberately simple forecasting baselines for daily alert counts.

The goal of this module is not to predict air raid alerts accurately. It is to
test how much predictive signal exists in the historical counts alone. If even
a fair model cannot beat a flat line, that is the finding: alert spikes are
driven by external military factors that are absent from the data.
"""
import numpy as np
import pandas as pd


def historical_mean_forecast(train: pd.DataFrame, test: pd.DataFrame) -> pd.Series:
    """Predict every test day as the mean of the training period."""
    mean_value = train["total_alerts"].mean()
    return pd.Series(mean_value, index=test["date"], name="historical_mean")


def naive_forecast(daily: pd.DataFrame, test: pd.DataFrame) -> pd.Series:
    """Predict each day as the previous day's value (t+1 = t). No peeking."""
    base = daily.set_index("date")["total_alerts"]
    return base.shift(1).reindex(test["date"]).rename("naive")


def rolling_forecast(daily: pd.DataFrame, test: pd.DataFrame, window: int = 7) -> pd.Series:
    """Predict each day as the mean of the previous ``window`` days. No peeking."""
    base = daily.set_index("date")["total_alerts"]
    rolled = base.rolling(window, min_periods=1).mean().shift(1)
    return rolled.reindex(test["date"]).rename(f"rolling_{window}d")


def mae(y_true, y_pred) -> float:
    y_true, y_pred = np.asarray(y_true, float), np.asarray(y_pred, float)
    return float(np.mean(np.abs(y_true - y_pred)))


def rmse(y_true, y_pred) -> float:
    y_true, y_pred = np.asarray(y_true, float), np.asarray(y_pred, float)
    return float(np.sqrt(np.mean((y_true - y_pred) ** 2)))


def score_baselines(test: pd.DataFrame, predictions: dict) -> pd.DataFrame:
    """
    Score each named prediction Series against the test actuals.

    Returns a table of MAE and RMSE, sorted best (lowest MAE) first.
    """
    y_true = test.set_index("date")["total_alerts"]
    rows = []
    for name, pred in predictions.items():
        pred = pred.reindex(y_true.index)
        rows.append({"model": name, "MAE": round(mae(y_true, pred), 2),
                     "RMSE": round(rmse(y_true, pred), 2)})
    return pd.DataFrame(rows).sort_values("MAE").reset_index(drop=True)
