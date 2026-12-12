
import os
from pathlib import Path

import gspread
from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parents[2]

load_dotenv(PROJECT_ROOT / ".env")


# Render Secret File path
RENDER_CREDENTIALS_PATH = Path(
    "/etc/secrets/google_credentials.json"
)

# Local and Render credentials support
if RENDER_CREDENTIALS_PATH.exists():
    CREDENTIALS_PATH = RENDER_CREDENTIALS_PATH
else:
    CREDENTIALS_PATH = (
        PROJECT_ROOT
        / "credentials"
        / "google_credentials.json"
    )

# Google Sheet name
SHEET_NAME = os.getenv(
    "GOOGLE_SHEET_NAME",
    "Restaurant_Database"
)


def connect_to_sheets():

    if not CREDENTIALS_PATH.exists():
        raise FileNotFoundError(
            f"Google credentials file not found: {CREDENTIALS_PATH}"
        )

    client = gspread.service_account(
        filename=str(CREDENTIALS_PATH)
    )

    spreadsheet = client.open(SHEET_NAME)

    return spreadsheet


def get_sheet_data(sheet_name):

    spreadsheet = connect_to_sheets()

    worksheet = spreadsheet.worksheet(sheet_name)

    return worksheet.get_all_records()


def get_menu():

    return get_sheet_data("Prices")


if __name__ == "__main__":

    print("Connecting to Google Sheets...")

    try:
        prices = get_sheet_data("Prices")
        inventory = get_sheet_data("Inventory")

        print("\nPrices:")
        print(prices)

        print("\nInventory:")
        print(inventory)

        print("\nGoogle Sheets connected successfully!")

    except Exception as error:
        print("Error:", error)
