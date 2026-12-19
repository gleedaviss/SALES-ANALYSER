from pathlib import Path

import matplotlib.pyplot
matplotlib.use("Agg")  #Use a non-interactive backend for headless environments
import matplotlib.pyplot as plt
import pandas as pd


import analyze


CHARTS = Path("charts")
plt.rcParams.update({"figure.dpi": 120, "axes.spines.top": False, "axes.spines.right": False})


def monthly_trend(monthly: pd.DataFrame, forecast: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(10,5))
    ax.plot(monthly["month"], monthly["revenue"], marker="o", label="Revenue")
    ax.plot(monthly["month"], monthly["rolling_3m_revenue"], linestyle="--", label = "3-month average")
    ax.plot(forecast["month"], forecast["forecast_revenue"], marker="o", linestyle=":", color= "tab:red", label="Forecast")
    ax.set_title("Monthly revenue and forecast")
    ax.set_ylabel("Revenue")
    ax.legend()
    fig.tight_layout()
    fig.savefig(CHARTS / "01_monthly_trend.png")
    plt.close(fig)


def bar(table: pd.DataFrame, col: str, title: str, filename: str) -> None:
    fig, ax = plt.subplots(figsize=(8,5))
    ordered = table.sort_values("revenue")
    ax.barh(ordered[col], ordered["revenue"], color="tab:blue")
    ax.set_title(title)
    ax.set_xlabel("Revenue")
    for y, v in enumerate(ordered["revenue"]):
        ax.text(v, y, f"{v:,.0f}", va="center", fontsize=8)
    fig.tight_layout()
    fig.savefig(CHARTS / filename)
    plt.close(fig)


def heatmap(df: pd.DataFrame) -> None:
    pivot = df.pivot_table(index= "region", columns="category",
                           values = "revenue", aggfunc = "sum")
    fig, ax = plt.subplots(figsize=(8, 5))
    im = ax.imshow(pivot.values, cmap="Blues", aspect="auto")
    ax.set_xticks(range(len(pivot.columns)), pivot.columns, rotation=30)
    ax.set_yticks(range(len(pivot.index)), pivot.index)
    for i in range(pivot.shape[0]):
        for j in range(pivot.shape[1]):
            ax.text(j,i, f"{pivot.values[i,j]:,.0f}", ha = "center",
                    va = "center", fontsize=7)
    ax.set_title("Revenue by region and category")
    fig.colorbar(im, ax=ax)
    fig.tight_layout()
    fig.savefig(CHARTS / "04_REGION_category_heatmap.png")
    plt.close(fig)


def main() -> None:
    CHARTS.mkdir(exist_ok=True)
    res = analyze.main()
    df = analyze.load()
    monthly_trend(res["monthly"], res["forecast"])
    bar(res["by_product"], "product", "Revenue by product", "02_by_product.png")
    bar(res["by_region"], "region", "Revenue by region", "03_by_region.png")
    heatmap(df)
    print(f"\nSaved charts to {CHARTS}/")


if __name__ == "__main__":
    main()

    


