"""Downloads 2026 US public holidays for db/data/holidays.csv."""

import csv
from pathlib import Path

import requests


YEAR = 2026
COUNTRY_CODE = "US"
SOURCE_URL = f"https://date.nager.at/api/v3/PublicHolidays/{YEAR}/{COUNTRY_CODE}"
DATA_DIR = Path(__file__).parent / "data"
OUTPUT_FILE = DATA_DIR / "holidays.csv"


def download_holidays():
    response = requests.get(SOURCE_URL, timeout=30)
    response.raise_for_status()
    holidays = response.json()

    if not isinstance(holidays, list):
        raise ValueError("Holiday API did not return a list")

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    fieldnames = ["date", "name", "local_name", "country_code", "types"]
    with OUTPUT_FILE.open("w", newline="", encoding="utf-8") as output:
        writer = csv.DictWriter(output, fieldnames=fieldnames)
        writer.writeheader()
        for holiday in holidays:
            writer.writerow(
                {
                    "date": holiday["date"],
                    "name": holiday["name"],
                    "local_name": holiday["localName"],
                    "country_code": holiday["countryCode"],
                    "types": ";".join(holiday["types"]),
                }
            )

    return len(holidays)


if __name__ == "__main__":
    row_count = download_holidays()
    print(f"Downloaded {row_count} holidays to {OUTPUT_FILE}")
