"""Brent crude oil price analysis (daily data, 1987 onwards).

Why oil? Fuel is one of the biggest costs in shipping, so oil price swings
feed into freight rates. This script cleans the data, runs SQL queries
(via SQLite) and Python analysis, and saves two charts plus a summary.

Run:  python analysis.py
"""
import sqlite3
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

DATA = Path("data/brent-daily.csv")
OUT = Path("outputs")
OUT.mkdir(exist_ok=True)

# ---------- 1. Load and clean ----------
df = pd.read_csv(DATA, parse_dates=["Date"])
df.columns = ["date", "price"]
before = len(df)
df = df.dropna().drop_duplicates("date").sort_values("date")
df = df[df["price"] > 0]
print(f"Rows loaded: {before}, after cleaning: {len(df)}")
print(f"Date range: {df.date.min():%Y-%m-%d} to {df.date.max():%Y-%m-%d}")

# ---------- 2. SQL (SQLite in memory) ----------
con = sqlite3.connect(":memory:")
df.assign(date=df.date.dt.strftime("%Y-%m-%d")).to_sql("brent", con, index=False)

yearly_sql = """
SELECT substr(date, 1, 4)           AS year,
       ROUND(AVG(price), 2)         AS avg_price,
       ROUND(MIN(price), 2)         AS min_price,
       ROUND(MAX(price), 2)         AS max_price,
       ROUND(MAX(price) - MIN(price), 2) AS range
FROM brent
GROUP BY year
ORDER BY year;
"""
yearly = pd.read_sql(yearly_sql, con)
yearly.to_csv(OUT / "yearly_summary.csv", index=False)

# The window function (LAG) is wrapped in a subquery so we can sort on it
top_swings_sql = """
SELECT * FROM (
  SELECT date, price,
         ROUND(100.0 * (price - LAG(price) OVER (ORDER BY date))
               / LAG(price) OVER (ORDER BY date), 1) AS pct_change
  FROM brent
)
WHERE pct_change IS NOT NULL
ORDER BY ABS(pct_change) DESC
LIMIT 10;
"""
swings = pd.read_sql(top_swings_sql, con)
swings.to_csv(OUT / "top_10_daily_swings.csv", index=False)

# ---------- 3. Python analysis ----------
s = df.set_index("date")["price"]
monthly = s.resample("ME").mean()
ma12 = monthly.rolling(12).mean()
returns = s.pct_change().dropna()
vol_annual = returns.groupby(returns.index.year).std() * (252 ** 0.5) * 100

latest = s.iloc[-1]
last_year_avg = s[s.index > s.index.max() - pd.DateOffset(years=1)].mean()
prior_year_avg = s[(s.index <= s.index.max() - pd.DateOffset(years=1)) &
                   (s.index > s.index.max() - pd.DateOffset(years=2))].mean()
yoy = (last_year_avg / prior_year_avg - 1) * 100

# ---------- 4. Charts ----------
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False})

fig, ax = plt.subplots(figsize=(10, 4.5))
ax.plot(monthly.index, monthly.values, color="#9bb7d4", lw=1, label="Monthly average")
ax.plot(ma12.index, ma12.values, color="#1f3a5f", lw=2, label="12-month moving average")
events = {"2008-07-01": ("2008 peak", 150), "2020-04-01": ("COVID-19 crash", 12), "2022-03-01": ("Ukraine war", 150)}
ax.set_ylim(0, 165)
for d, (label, y) in events.items():
    d = pd.Timestamp(d)
    if monthly.index.min() <= d <= monthly.index.max():
        ax.axvline(d, color="grey", lw=0.8, ls="--")
        ax.text(d, y, " " + label, fontsize=8, va="center")
ax.set_title("Brent crude oil price, USD per barrel", pad=12)
ax.set_ylabel("USD / barrel")
ax.legend(frameon=False)
fig.tight_layout()
fig.savefig(OUT / "brent_price_trend.png", dpi=150)

fig, ax = plt.subplots(figsize=(10, 4))
ax.bar(vol_annual.index, vol_annual.values, color="#1f3a5f")
ax.set_title("Annualised price volatility by year (%)")
ax.set_ylabel("Volatility (%)")
fig.tight_layout()
fig.savefig(OUT / "annual_volatility.png", dpi=150)

# ---------- 5. Summary ----------
peak = s.idxmax()
trough_post_2000 = s[s.index.year >= 2000].idxmin()
summary = f"""Brent crude summary
-------------------
Latest price: ${latest:.2f} ({s.index.max():%Y-%m-%d})
Average, last 12 months: ${last_year_avg:.2f}  ({yoy:+.1f}% vs prior 12 months)
All-time high in data: ${s.max():.2f} on {peak:%Y-%m-%d}
Lowest since 2000: ${s[trough_post_2000]:.2f} on {trough_post_2000:%Y-%m-%d}
Most volatile year: {int(vol_annual.idxmax())} ({vol_annual.max():.0f}% annualised)
Calmest year: {int(vol_annual.idxmin())} ({vol_annual.min():.0f}% annualised)
"""
print(summary)
(OUT / "summary.txt").write_text(summary)
print("Top 10 daily swings:\n", swings.to_string(index=False))
