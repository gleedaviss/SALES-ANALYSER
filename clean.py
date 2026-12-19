from pathlib import Path

import pandas as pd

RAW = Path("data/raw/sales_raw.csv")
CLEAN = Path("data/clean/sales_clean.csv")

def parse_dates(series: pd.Series) -> pd.Series:
    #Hndle the two date formats in the file:YYYY-MM-DD and DD/MM/YYYY
    iso = pd.to_datetime(series, format="%Y-%m-%d", errors="coerce")
    uk = pd.to_datetime(series, format="%d/%m/%Y", errors="coerce")
    return iso.fillna(uk)


def clean(df: pd.DataFrame) -> pd.DataFrame:
    report = {"rows_start": len(df)}


    #1. Remove exact duplicate orders
    df = df.drop_duplicates(subset="order_id", keep="first")
    report["after_dedupe"] = len(df)

    #2. Dates
    df["order_date"] = parse_dates(df["order_date"])
    df = df.dropna(subset = ["order_date"])

    #3. Text columns: trim spaces, consistent Title Case
    for col in ["region", "channel", "product", "category"]:
        df[col] = df[col].astype("string").str.strip().str.title()
    df["channel"] = df["channel"].fillna("Unknown")

    #4. Unit price: fill missing with the median price of that product
    df["unit_price"] = df["unit_price"].fillna(
        df.groupby("product")["unit_price"].transform("median")
    )


    #5. Quantity: remove impossible outliers, fill missing with median
    df.loc[df["quantity"]> 50, "quantity"] = pd.NA
    df["quantity"] = df["quantity"].fillna(df["quantity"].median().astype(int))


    #6. Derived Columns
    df["revenue"] = (df["unit_price"] * df["quantity"]).round(2)
    df["year"] = df["order_date"].dt.year
    df["month"] = df["order_date"].dt.to_period("M").astype(str)
    df["month_name"] = df["order_date"].dt.strftime("%b")
    df["weekday"] = df["order_date"].dt.day_name()



    report["row_end"] = len(df)
    print("Cleaning report: ", report)
    return df.sort_values("order_date").reset_index(drop= True)
def main() -> pd.DataFrame:
    df = pd.read_csv(RAW)
    df = clean(df)
    CLEAN.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(CLEAN, index=False)
    print(f"Saved {len(df):,} clean rows to {CLEAN}")
    return df



if __name__ == "__main__":
    main()


