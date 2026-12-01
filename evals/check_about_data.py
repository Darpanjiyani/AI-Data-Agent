"""
Checks the "About the data" text in the app against the data itself, so the page never shows a
wrong number. No model and no database needed: it reads the CSVs that utils/feed_db.py loads.

    uv run python evals/check_about_data.py

The weather row is checked against data/demo/weather_daily.csv when that file exists (it is the
export the demo database was loaded from, and is not committed); otherwise only its arithmetic is
checked (cities x days).
"""

import sys
from datetime import date
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))
DATA = PROJECT_ROOT / "data"


def main() -> int:
    failures, passed = [], 0

    def expect(name, shown, actual):
        nonlocal passed
        if shown == actual:
            passed += 1
        else:
            failures.append(f"{name}: page shows {shown!r}, data has {actual!r}")

    try:
        from utils import about_data as about
    except ImportError as error:
        print(f"FAIL: utils/about_data.py is missing ({error})")
        return 1

    tables = {t["table"]: t for t in about.TABLES}
    csvs = {name: pd.read_csv(DATA / f"{name}.csv") for name in ("users", "vehicles", "rides", "payments", "ratings")}

    # Row counts
    for name, frame in csvs.items():
        expect(f"{name} rows", tables[name]["rows"], len(frame))

    users, rides = csvs["users"], csvs["rides"]
    expect("riders", about.RIDERS, int((users.user_type == "rider").sum()))
    expect("drivers", about.DRIVERS, int((users.user_type == "driver").sum()))
    expect("cities", sorted(about.CITIES), sorted(users.city.unique()))
    expect("ride statuses", sorted(about.RIDE_STATUSES), sorted(rides.status.unique()))
    expect("payment methods", sorted(about.PAYMENT_METHODS), sorted(csvs["payments"].payment_method.unique()))
    expect("payment statuses", sorted(about.PAYMENT_STATUSES), sorted(csvs["payments"].payment_status.unique()))
    expect("first ride", about.FIRST_DAY, pd.to_datetime(rides.requested_at).min().date())
    expect("last ride", about.LAST_DAY, pd.to_datetime(rides.requested_at).max().date())
    expect("rating scale", (1, 5), (int(csvs["ratings"].rating.min()), int(csvs["ratings"].rating.max())))

    # Weather: one row per city per day over the same period as the rides
    days = (about.LAST_DAY - about.FIRST_DAY).days + 1
    expect("weather rows = cities x days", tables["weather_daily"]["rows"], len(about.CITIES) * days)
    export = DATA / "demo" / "weather_daily.csv"
    if export.exists():
        weather = pd.read_csv(export)
        expect("weather rows (export)", tables["weather_daily"]["rows"], len(weather))
        expect("weather cities (export)", sorted(about.CITIES), sorted(weather.city.unique()))
        expect("weather first day (export)", about.FIRST_DAY, date.fromisoformat(str(weather.date.min())[:10]))
        expect("weather last day (export)", about.LAST_DAY, date.fromisoformat(str(weather.date.max())[:10]))
    else:
        print("note: data/demo/weather_daily.csv not found; weather checked by arithmetic only")

    for failure in failures:
        print(f"FAIL: {failure}")
    print(f"{passed}/{passed + len(failures)} checks passed")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
