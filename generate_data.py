from pathlib import Path

import pandas as pd
import numpy as np

RNG= np.random.default_rng(42)
N_ROWS= 3000

PRODUCTS= {
    "Laptop": ("Electronics", 650),
    "Phone": ("Electronics", 420),
    "Headphones": ("Electronics", 80),
    "Desk": ("Furniture", 220),
    "Chair": ("Furniture", 130),
    "notebook": ("Stationery", 4),
    "Pen Pack" : ("Stationery", 6),
    "Backpack": ("Accessories", 45),
    "Water Bottle": ("Accessories", 15),
}
REGIONS= ["Nairobi", "Mombasa", "Kisumu", "Nakuru","Eldoret"]
CHANNELS= ["Online", "In-store", "Wholesale"]

def build()-> pd.DataFrame:
    dates= pd.to_datetime("2025-01-01" )+ pd.to_timedelta(
        RNG.integers(0, 365, N_ROWS), unit="D"
    )
    products= RNG.choice(list(PRODUCTS), N_ROWS)
    #simple seasonality: more sales in Nov/Dec"
    keep= RNG.random(N_ROWS) < np.where(dates.month >= 11, 1.0, 0.8)
    df=pd.DataFrame(
        {
            "order_id": np.arange(1000, 1000 + N_ROWS),
            "order_date": dates,
            "region": RNG.choice(REGIONS, N_ROWS),
            "channel": RNG.choice(CHANNELS, N_ROWS, p=[0.5, 0.35, 0.15]),
            "product": products,
            "category": [PRODUCTS[p][0] for p in products],
            "unit_price": [
                round(PRODUCTS[p][1] * RNG.uniform(0.9, 1.1), 2) for p in products
            ],
            "quantity": RNG.integers(1, 6, N_ROWS),
        }
    )
    df = df[keep].reset_index(drop=True)


    #---add deliberate mess ----
    df["order_date"] = df["order_date"].dt.strftime("%Y-%m-%d")
    #---mixed date formats
    mix = RNG.choice(df.index, 60, replace=False)
    df.loc[mix, "order_date"] = pd.to_datetime(df.loc[mix, "order_date"]).dt.strftime(
    "%d/%m/%Y"
    )
    #---inconsistent casing / whitespace
    sloppy = RNG.choice(df.index, 60, replace=False)
    df.loc[sloppy, "region"] = df.loc[sloppy, "region"].str.upper() + " "
    # Missing values
    df.loc[RNG.choice(df.index, 50, replace=False), "quantity"] = np.nan
    df.loc[RNG.choice(df.index, 40, replace=False), "unit_price"] = np.nan
    df.loc[RNG.choice(df.index, 30, replace=False), "channel"] = np.nan
    #duplicates
    dupes = df.sample(25, random_state=1)
    df = pd.concat([df, dupes], ignore_index=True)
    #bad outlier
    df.loc[RNG.choice(df.index, 3, replace=False), "quality"] = 999
    return df.sample(frac=1, random_state=7).reset_index(drop=True)

if __name__ == "__main__":
    out = Path("data/raw")
    out.mkdir(parents=True, exist_ok=True)
    data=build()
    data.to_csv(out / "sales_raw.csv", index=False)
    print(f"Wrote {len(data):,} rows to {out / 'sales_raw.csv'}")
    




