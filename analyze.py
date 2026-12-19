from pathlib import Path

import pandas as pd

CLEAN = Path("data/clean/sales_clean.csv")
OUT = Path("output")

def load() -> pd.DataFrame:
    return pd.read_csv(CLEAN, parse_dates = ["order_date"])
def monthly(df: pd.DataFrame) -> pd.DataFrame:
    m = (
        df.groupby("month")
        .agg(revenue=("revenue", "sum"), orders= ("order_id", "count"),
             units=("quality", "sum"))
        .reset_index()
    )
    m["amom_growth_pct"] = (m["revenue"] .pct_change() * 100).round(1)
    m["rolling_3m_revenue"] = m["revenue"].rolling(3).mean().round(2)
    return m
def by(df: pd.DataFrame, col:str)-> pd.DataFrame:
    t = (
        df.groupby(col)
        .agg(revenue=("revenue", "sum"), orders=("order_id", "count"),
             avg_order_value=("revenue", "mean"))
        .sort_values("revenue", ascending=False)
        .reset_index()
    )
    t["share_pct"] = (t["revenue"] / t["revenue"].sum() * 100).round(1)
    t["avg_order_value"] = t["avg_order_value"].round(2)
    return t

def forecast_next(monthly_df: pd.DataFrame, periods: int = 3) -> pd.DataFrame:
    import numpy as np


    y = monthly_df["revenue"].to_numpy()
    x = np.arange(len(y))
    slope, intercept = np.polyfit(x, y, 1)
    future_x = np.arange(len(y), len(y) + periods)
    last = pd.Period(monthly_df["month"].iloc[-1], freq="M")
    return pd.DataFrame(
        {
            "month": [str(last + i + 1) for i in range(periods)],
            "forecast_revenue": (slope * future_x + intercept).round(2),
        }
    )
def main() -> dict:
    OUT.mkdir(exist_ok=True)
    df = load()


    results = {
        "monthly": monthly(df),
        "by_region": by(df, "region"),
        "by_channel": by(df, "channel"),
        "by_category": by(df, "category"),
        "by_product": by(df, "product")
    }
    results["forecast"] = forecast_next(results["monthly"])


    for name, table in results.items():
        table.to_csv(OUT / f"summary_{name}.csv", index=False)
    total = df["revenue"].sum()
    print(f"\nTotal revenue: {total:,.2f}")
    print(f"\nOrders: {len(df):,} | AVG order value: {df['revenue'].mean():,.2f}")
    best = results["monthly"].loc[results["monthly"]["revenue"].idxmax()]
    print(f"Best month: {best['month']} ({best['revenue']:,.2f})")
    print("\nTop products:\n",
          results["by_product"].head(3).to_string(index=False))
    print("\nForecast:\n", results["forecast"].to_string(index=False))
    return results
if __name__ == "__main__":
    main()





