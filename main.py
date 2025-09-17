import json
import gspread
from google.oauth2.service_account import Credentials


#SPREADSHEET_URL = Write the google sheet url in "" over here
# SHEET_NAME = Write the name of the tab in "" over here
JSON_FILE = "statistics.json"

PAGE_MAPPING = {
    # Add your pages like this, making sure the names are correctly written
    # "Homepage": "Homepage"
    
}


def main():
    # Authenticate
    scope = ["https://www.googleapis.com/auth/spreadsheets", "https://www.googleapis.com/auth/drive"]
    creds = Credentials.from_service_account_file("credentials.json", scopes=scope)
    client = gspread.authorize(creds)

    # Open Google Sheet
    sheet = client.open_by_url(SPREADSHEET_URL)
    worksheet = sheet.worksheet(SHEET_NAME)

    # Load statistics.json
    with open(JSON_FILE, "r") as f:
        data = json.load(f)

    # Find first empty row in column C
    col_c_values = worksheet.col_values(2)  # Change the integer to the Column where your values should start
    first_empty_row = len(col_c_values) + 1

    rows = []
    for sheet_page, json_key in PAGE_MAPPING.items():
        stats = data.get(json_key, {})
        row = [
            sheet_page, 
            round(stats.get("meanResTime", 0), 2) if "meanResTime" in stats else "", 
            round(stats.get("medianResTime", 0), 2) if "medianResTime" in stats else "",
            round(stats.get("throughput", 0), 2) if "throughput" in stats else ""    
        ]
        rows.append(row)

    worksheet.update(
        f"B{first_empty_row}:E{first_empty_row + len(rows) - 1}",
        rows,
        value_input_option="RAW" 
    )
    worksheet.format("C:E", {"numberFormat": {"type": "NUMBER", "pattern": "0.00"}})


    print(f"✅ Uploaded {len(rows)} rows into '{SHEET_NAME}' starting from the empty column.")

if __name__ == "__main__":
    main()
