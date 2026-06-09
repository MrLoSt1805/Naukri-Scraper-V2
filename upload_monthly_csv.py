import pandas as pd
import gspread
from google.oauth2.service_account import Credentials
from datetime import datetime

# =========================
# CONFIG
# =========================
CSV_PATH = "data/naukri_jobs.csv"
SPREADSHEET_NAME = "Monthly Job Market Analysis"

# 🔧 ABSOLUTE PATH (MUST MATCH run.py)
SERVICE_ACCOUNT_FILE = "/app/service_account.json"

# 🔁 TEMPORARY TESTING FLAG
OVERWRITE_EXISTING_MONTH = True   # ❗ set to False for production

# Monthly sheet name: YYYY_MM
MONTH_SHEET = datetime.now().strftime("%Y_%m")

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]

# =========================
# AUTHENTICATION
# =========================
creds = Credentials.from_service_account_file(
    SERVICE_ACCOUNT_FILE,
    scopes=SCOPES
)

client = gspread.authorize(creds)
spreadsheet = client.open(SPREADSHEET_NAME)

# =========================
# LOAD CSV
# =========================
df = pd.read_csv(CSV_PATH)

# Sheets API does NOT accept NaN / inf
df = df.replace([float("inf"), float("-inf")], "").fillna("")

# Add month column (used later for comparisons)
df["scrape_month"] = MONTH_SHEET

# =========================
# CREATE / OVERWRITE MONTHLY SHEET
# =========================
existing_sheets = [ws.title for ws in spreadsheet.worksheets()]

if MONTH_SHEET in existing_sheets:
    if OVERWRITE_EXISTING_MONTH:
        print(f"🔁 Overwriting existing sheet: {MONTH_SHEET}")
        worksheet = spreadsheet.worksheet(MONTH_SHEET)
        worksheet.clear()
    else:
        raise Exception(
            f"❌ Sheet '{MONTH_SHEET}' already exists. "
            "Aborting to prevent overwrite."
        )
else:
    worksheet = spreadsheet.add_worksheet(
        title=MONTH_SHEET,
        rows=str(len(df) + 5),
        cols=str(len(df.columns) + 5)
    )

# =========================
# UPLOAD DATA
# =========================
worksheet.update(
    [df.columns.tolist()] + df.values.tolist()
)

print(f"✅ CSV uploaded successfully to sheet: {MONTH_SHEET}")
print("📄 Spreadsheet URL:", spreadsheet.url)
