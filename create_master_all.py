import pandas as pd
import gspread
from google.oauth2.service_account import Credentials
import re

# =========================
# CONFIG
# =========================
SPREADSHEET_NAME = "Monthly Job Market Analysis"
SERVICE_ACCOUNT_FILE = "service_account.json"
MASTER_SHEET_NAME = "master_all"

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]

# =========================
# AUTH
# =========================
creds = Credentials.from_service_account_file(
    SERVICE_ACCOUNT_FILE,
    scopes=SCOPES
)

client = gspread.authorize(creds)
spreadsheet = client.open(SPREADSHEET_NAME)

# =========================
# FIND MONTHLY SHEETS
# =========================
month_pattern = re.compile(r"^\d{4}_\d{2}$")

monthly_sheets = [
    ws for ws in spreadsheet.worksheets()
    if month_pattern.match(ws.title)
]

if not monthly_sheets:
    raise Exception("❌ No monthly sheets found (YYYY_MM).")

print(f"📊 Found monthly sheets: {[ws.title for ws in monthly_sheets]}")

# =========================
# READ DATA (ALLOW EMPTY)
# =========================
all_dfs = []
header_ref = None

for ws in monthly_sheets:
    values = ws.get_all_values()

    if not values:
        continue

    header = values[0]
    header_ref = header

    if len(values) > 1:
        rows = values[1:]
        df = pd.DataFrame(rows, columns=header)
        all_dfs.append(df)
    else:
        print(f"⚠️ Sheet {ws.title} has headers only.")

if header_ref is None:
    raise Exception("❌ No headers found in monthly sheets.")

# =========================
# BUILD master DataFrame
# =========================
if all_dfs:
    master_df = pd.concat(all_dfs, ignore_index=True)
else:
    # Create empty DF with headers only
    master_df = pd.DataFrame(columns=header_ref)

# Safety cleanup
master_df = master_df.replace([float("inf"), float("-inf")], "").fillna("")

# =========================
# CREATE / RESET master_all
# =========================
existing_titles = [ws.title for ws in spreadsheet.worksheets()]

if MASTER_SHEET_NAME in existing_titles:
    master_ws = spreadsheet.worksheet(MASTER_SHEET_NAME)
    master_ws.clear()
else:
    master_ws = spreadsheet.add_worksheet(
        title=MASTER_SHEET_NAME,
        rows="1000",
        cols=str(len(master_df.columns) + 5)
    )

# =========================
# UPLOAD master_all
# =========================
master_ws.update(
    [master_df.columns.tolist()] + master_df.values.tolist()
)

print("✅ master_all sheet created/updated successfully")

if master_df.empty:
    print("⚠️ master_all currently has headers only (no data yet)")
else:
    print(f"📈 Total records in master_all: {len(master_df)}")
