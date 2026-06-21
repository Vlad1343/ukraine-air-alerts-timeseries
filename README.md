# KSE AI Agentic Summer School: Stage 2

# Time Series Analysis of Air Raid Alerts in Ukraine

A data analysis of four years of air raid alerts across Ukraine, from the start
of the full-scale invasion in March 2022 to October 2025. The project describes
how, where, and when alerts occur, and then tests honestly whether daily alert
counts can be forecast from their own history.

The headline result is a deliberately negative one. Simple forecasting models
cannot beat a flat line, and that is the point: alert spikes are driven by
external military decisions that are not present in the data, so the historical
counts cannot predict them. The data is well suited to describing patterns, and
poorly suited to predicting future attacks. This analysis shows exactly why.

## The dataset

The data is the publicly available
[Ukrainian Air Raid Sirens Dataset](https://github.com/Vadimkin/ukrainian-air-raid-sirens-dataset)
(MIT licensed, official source). Each row is one alert, with its oblast, the
administrative level, and the start and end timestamps in UTC.

The raw file holds 271,894 rows across mixed administrative levels. After
cleaning it down to a consistent, trustworthy series there are 64,678
oblast-level alerts spanning 25 oblasts. Three data quality issues had to be
handled first, and finding them was a large part of the work.

## Data quality issues found and fixed

These were not obvious from the file. Each was caught by checking the output of
a step rather than trusting it.

1. **Every alert was stored twice.** Filtering to oblast level left 130,049
   rows, but only 65,128 were unique on oblast, start, and end. Almost every
   alert appeared as an exact duplicate, which would have doubled every count.
   The fix removes exact duplicates during cleaning.

2. **Reporting coverage collapses after October 2025.** The daily series falls
   from around 23 alerts per day in October 2025 to near zero through 2026,
   while a third of the days in those months go missing entirely. That is a
   data feed breaking, not a quiet war. The analysis is restricted to the
   consistently reported range, up to 31 October 2025.

3. **Timestamps are in UTC, not Kyiv time.** Read directly, every hour-of-day
   conclusion would be off by about two hours. All time features are converted
   to Kyiv local time (Europe/Kyiv, with daylight saving handled correctly).

## Key findings

### National trend over time

Alert intensity rose sharply in early 2022 and then stayed broadly stable, wave
upon wave, with no clear long-term trend. The busiest single day was Ukraine's
Independence Day, 24 August 2022, with 189 alerts.

![Total alerts per day](figures/total_alerts_per_day.png)

A 7-day rolling mean makes the trend readable through the daily noise. It was
also this view that exposed the coverage collapse at the end of the series.

![Daily total with 7-day rolling mean](figures/daily_alerts_rolling7d.png)

### Which regions are affected most

The most alerted regions are all on or near the front line: Donetsk,
Zaporizhzhia, and Kharkiv lead, followed by Dnipro, Sumy, and the other border
and southern oblasts. The geography is exactly what one would expect, which is a
useful sanity check on the data.

![Top 10 oblasts by alerts](figures/top10_oblasts_alerts.png)

### What time of day alerts begin

In Kyiv local time, alerts are most likely to begin around midday and in the
evening, and least likely in the early morning hours. Alerts occur at every hour
of the day. Note that this reflects when an alert is activated, not the precise
moment of a strike.

![Alert start hours, Kyiv time](figures/hour_started_kyiv_hist.png)

### How long alerts last

Durations are heavy-tailed. The median alert lasts about 40 minutes, but a small
number run for hours or even days (the longest is roughly 88 hours, a continuous
alert over a front-line oblast). The histogram is capped at 300 minutes, which
covers 96% of alerts; the remaining 4% are reported separately as outliers.

![Alert durations up to 300 minutes](figures/duration_hist_capped_300.png)

### Can daily alerts be forecast?

Three deliberately simple baselines were tested on a held-out last 60 days: a
flat historical mean, a naive "tomorrow equals today", and a 7-day rolling mean.
None was allowed to peek at the day it predicts.

| Model | MAE | RMSE |
| --- | --- | --- |
| 7-day rolling mean | 8.22 | 10.08 |
| Naive (yesterday) | 11.63 | 14.24 |
| Historical mean | 27.02 | 28.80 |

The best model's RMSE of 10.08 is about equal to the test set's own standard
deviation of 10.0. In plain terms, the best forecast is no better than drawing a
flat line at the correct average. It captures the overall level but predicts
none of the actual day-to-day spikes, because those spikes come from outside the
data.

![Actual vs baselines over the test period](figures/test_actual_vs_baselines.png)

## Project structure

```
ukraine-air-alerts/
├── data/
│   └── official_alerts.csv          Raw dataset (official source)
├── figures/                         All generated figures
├── src/
│   ├── load.py                      Read the CSV, parse timestamps
│   ├── clean.py                     Filter, deduplicate, cut off, add duration
│   ├── features.py                  Time features in Kyiv local time
│   ├── aggregate.py                 Daily series and train/test split
│   ├── forecast.py                  Baselines and scoring
│   └── plots.py                     Figure builders
├── analysis.ipynb                   Narrative notebook (full story)
├── main.py                          Reproduce everything from the command line
├── requirements.txt
└── README.md
```

## How to run

The dataset is included in `data/`, so no download is needed.

1. Clone the repository and enter it:

   ```bash
   git clone <repository-url>
   cd ukraine-air-alerts
   ```

2. Create a virtual environment and install the dependencies:

   ```bash
   python -m venv .venv
   source .venv/bin/activate        # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. Reproduce the whole analysis from the command line. This regenerates every
   figure in `figures/` and prints the data audit and forecast scores:

   ```bash
   python main.py
   ```

4. Or read the full narrative version with explanations alongside each step:

   ```bash
   jupyter notebook analysis.ipynb
   ```
