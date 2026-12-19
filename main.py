import clean
import charts
import export_excel
import analyze
import generate_data
from pathlib import Path


def run() -> None:
    raw = Path("data/raw/sales_raw.csv")
    if not raw.exists():
        raw.parent.mkdir(parents=True, exist_ok=True)
        generate_data.build().to_csv(raw, index=False)
        print("Generated sample data")
    clean.main()
    analyze.main()
    charts.main()
    export_excel.main()
    print("\nDone. Open Output/sales_report.xlsx and charts/, "
          "and load data/clean/sales_clean.csv into Tableau")
if __name__ == "__main__":
    run()










