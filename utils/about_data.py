"""
What the ride-sharing data is about, shown in the app's "About the data" section.

Every number here is checked against the data by evals/check_about_data.py, so update both
together if the dataset changes.
"""

from datetime import date

CITIES = ["Toronto", "Montreal", "Ottawa", "Vancouver", "Calgary", "Edmonton", "Winnipeg", "Halifax"]
FIRST_DAY = date(2025, 1, 1)   # first ride request, and first day of weather
LAST_DAY = date(2026, 7, 30)   # last ride request, and last day of weather
RIDERS, DRIVERS = 7_000, 3_000
RIDE_STATUSES = ["completed", "cancelled", "in_progress", "requested"]
PAYMENT_METHODS = ["credit_card", "debit_card", "paypal", "apple_pay", "google_pay"]
PAYMENT_STATUSES = ["completed", "failed", "refunded"]

TABLES = [
    {"table": "users", "rows": 10_000,
     "row": f"A rider or a driver ({RIDERS:,} riders, {DRIVERS:,} drivers), with their home city and sign-up date"},
    {"table": "vehicles", "rows": 3_000,
     "row": "A driver's car: make, model, year and colour"},
    {"table": "rides", "rows": 20_000,
     "row": "A ride request: when, pickup and drop-off points, distance, fare, surge, status "
            "(completed, cancelled, in progress, requested) and why it was cancelled"},
    {"table": "payments", "rows": 16_073,
     "row": "The payment for a completed ride: amount, method (cards, PayPal, Apple Pay, Google Pay) "
            "and status (completed, failed, refunded)"},
    {"table": "ratings", "rows": 12_000,
     "row": "A rider's 1 to 5 star rating of a completed ride, with a comment"},
    {"table": "weather_daily", "rows": 4_608, "weather": True,
     "row": "One city's weather on one day: high and low temperature, rain, snow, wind"},
]


def summary(weather: bool) -> str:
    period = f"{FIRST_DAY:%B %Y} to {LAST_DAY:%B %Y}"
    text = (f"A made-up ride-sharing company in **8 Canadian cities** ({', '.join(CITIES)}). "
            f"Riders request rides, drivers complete them, riders pay and rate them, from {period}.")
    if weather:
        text += " Alongside it: **real daily weather** for each city over the same period."
    return text


def table_markdown(weather: bool) -> str:
    lines = ["| Table | One row is | Rows |", "|---|---|---:|"]
    for t in TABLES:
        if t.get("weather") and not weather:
            continue
        lines.append(f"| `{t['table']}` | {t['row']} | {t['rows']:,} |")
    return "\n".join(lines)


def how_it_connects(weather: bool) -> str:
    notes = [
        "Riders and drivers are both in `users`; each ride links to one rider and one driver.",
        "A ride's city is its rider's city (rides have no city column).",
        "Payments and ratings link to rides; only completed rides are paid and rated.",
    ]
    if weather:
        notes.append("Weather joins to rides by city and day, so you can ask things like "
                     "\"Do more rides get cancelled on snowy days?\"")
    notes.append("Not in the data: tips, promo codes, driver age, street addresses"
                 + (", or weather outside these dates." if weather else "."))
    return "\n".join(f"- {note}" for note in notes)
