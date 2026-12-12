# Brent Crude Oil Price Analysis (1987 to present)

A small analytics project in **Python and SQL** that cleans a public daily oil-price dataset, finds the main trends and shocks, and produces charts and a summary.

**Why oil?** Fuel is one of the largest costs in shipping, so oil price swings feed into freight rates. I work in freight market intelligence, so this is a natural first look at one of the drivers behind the numbers I report on.

## Questions answered
1. How have Brent prices moved over nearly 40 years, and what is the underlying trend?
2. Which years were the most and least volatile?
3. What were the biggest one-day moves?
4. How do the last 12 months compare with the 12 before?

## What the script does
| Step | Tool | Output |
|------|------|--------|
| Load, clean, de-duplicate | pandas | row counts and date range |
| Yearly average, min, max, range | SQL (SQLite) | `outputs/yearly_summary.csv` |
| Top 10 daily price swings | SQL window function (`LAG`) | `outputs/top_10_daily_swings.csv` |
| Monthly average, 12-month moving average | pandas | `outputs/brent_price_trend.png` |
| Annualised volatility by year | pandas | `outputs/annual_volatility.png` |
| Headline numbers | Python | `outputs/summary.txt` |

## Selected results
![Brent price trend](outputs/brent_price_trend.png)

- The data runs from 20 May 1987 to 8 Dec 2026 (9,147 daily prices after cleaning).
- The all-time high in the data is **$143.95 (3 Jul 2008)**.
- **2020 was the most volatile year** (about 110% annualised), with the lowest price since 2000 of **$9.12 (21 Apr 2020)**. Eight of the ten biggest one-day moves happened between March and May 2020.
- 2013 was the calmest year (about 18% annualised).
- The latest 12-month average is about **$94**, around 35% higher than the 12 months before.

## How to run
```bash
pip install -r requirements.txt
python analysis.py
```

## Data
Daily Brent spot prices from the open [datasets/oil-prices](https://github.com/datasets/oil-prices) repository (originally from the US Energy Information Administration). A copy is saved in `data/`.

## Limitations and next steps
- This looks at oil prices only. It does not yet prove a link to freight rates.
- Next step: add a freight-rate series (for example a public container or bulk freight index) and test how closely it follows oil with a lag.
- Add a Power BI or Streamlit dashboard on top of the yearly summary.
