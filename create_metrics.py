# import pandas as pd
# import gspread
# from google.oauth2.service_account import Credentials


# # ============================================================
# # TODO:
# # Switch to APPEND MODE (Mode B) after testing:
# # - Remove ws.clear()
# # - Add run_timestamp column
# # - Append sections instead of overwriting
# # ============================================================


# # =========================
# # CONFIG
# # =========================
# SPREADSHEET_NAME = "Monthly Job Market Analysis"
# SERVICE_ACCOUNT_FILE = "service_account.json"
# METRICS_SHEET_NAME = "metrics_data"

# SCOPES = [
#     "https://www.googleapis.com/auth/spreadsheets",
#     "https://www.googleapis.com/auth/drive"
# ]

# # =========================
# # AUTH
# # =========================
# creds = Credentials.from_service_account_file(
#     SERVICE_ACCOUNT_FILE,
#     scopes=SCOPES
# )
# client = gspread.authorize(creds)
# spreadsheet = client.open(SPREADSHEET_NAME)

# # =========================
# # LOAD / RESET metrics_data
# # =========================
# existing_titles = [ws.title for ws in spreadsheet.worksheets()]

# if METRICS_SHEET_NAME in existing_titles:
#     ws = spreadsheet.worksheet(METRICS_SHEET_NAME)
#     ws.clear()
# else:
#     ws = spreadsheet.add_worksheet(
#         title=METRICS_SHEET_NAME,
#         rows="3000",
#         cols="30"
#     )

# # =========================
# # HELPER: WRITE METRIC SECTION
# # =========================
# def write_section(title, df, spacer_rows=4):
#     rows = []

#     # Section title
#     rows.append([title])
#     rows.append([])

#     # Header
#     rows.append(df.columns.tolist())

#     # Data
#     rows.extend(df.values.tolist())

#     # Spacing between metric tables
#     for _ in range(spacer_rows):
#         rows.append([])

#     ws.append_rows(rows, value_input_option="RAW")


# # =========================
# # HELPER: FORMAT ROLE-GROUPED TABLES
# # =========================
# def format_grouped_role_table(df, role_col="job"):
#     """
#     Shows role/location once, blanks it for subsequent rows
#     """
#     formatted_rows = []

#     for role, group in df.groupby(role_col):
#         first = True
#         for _, row in group.iterrows():
#             formatted_rows.append({
#                 role_col: role if first else "",
#                 **{k: row[k] for k in df.columns if k != role_col}
#             })
#             first = False

#     return pd.DataFrame(formatted_rows)


# # =========================
# # LOAD BACKEND METRICS
# # =========================
# metrics_files = [
#     ("Top Companies", "outputs/metrics/top_companies.csv"),
#     ("Jobs by Location", "outputs/metrics/jobs_by_location.csv"),
#     ("Experience Ranges", "outputs/metrics/experience_ranges.csv"),
#     ("Experience Demand (Normalized)", "outputs/metrics/experience_bucket_summary.csv"),
#     ("Top Skills", "outputs/metrics/top_skills.csv"),
#     ("Role Buckets", "outputs/metrics/role_buckets.csv"),
#     ("Skills per Role", "outputs/metrics/skills_for_roles.csv"),
#     ("Top Jobs by Location", "outputs/metrics/location_role_skill.csv"),
#     ("Avg Experience by Role", "outputs/metrics/avg_exp_by_role.csv"),
# ]

# import os

# for title, path in metrics_files:
#     if not os.path.exists(path):
#         print(f"⚠️ Skipping '{title}' – file not found: {path}")
#         continue

#     df = pd.read_csv(path)

#     if title in ("Skills per Role", "Top Jobs by Location"):
#         df = format_grouped_role_table(df, role_col=df.columns[0])

#     write_section(title, df)


# print("✅ metrics_data sheet overwritten with latest backend metrics")





import os
import numpy as np
import pandas as pd
import gspread
from google.oauth2.service_account import Credentials


# ============================================================
# CONFIG
# ============================================================
SPREADSHEET_NAME = "Monthly Job Market Analysis"
SERVICE_ACCOUNT_FILE = "service_account.json"
METRICS_SHEET_NAME = "metrics_data"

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
# LOAD / RESET metrics_data
# =========================
existing_titles = [ws.title for ws in spreadsheet.worksheets()]

if METRICS_SHEET_NAME in existing_titles:
    ws = spreadsheet.worksheet(METRICS_SHEET_NAME)
    ws.clear()
else:
    ws = spreadsheet.add_worksheet(
        title=METRICS_SHEET_NAME,
        rows="3000",
        cols="30"
    )


# =========================
# 🔑 SANITIZATION (CRITICAL FIX)
# =========================
def sanitize_df(df: pd.DataFrame) -> pd.DataFrame:
    """
    Make DataFrame JSON-safe for Google Sheets.
    Replaces NaN, inf, -inf with empty strings.
    """
    df = df.copy()

    df.replace([np.inf, -np.inf], "", inplace=True)
    df.fillna("", inplace=True)

    return df


# =========================
# HELPER: WRITE METRIC SECTION
# =========================
def write_section(title, df, spacer_rows=4):
    df = sanitize_df(df)

    rows = []

    # Section title
    rows.append([title])
    rows.append([])

    # Header
    rows.append(df.columns.tolist())

    # Data
    rows.extend(df.values.tolist())

    # Spacing between metric tables
    for _ in range(spacer_rows):
        rows.append([])

    ws.append_rows(rows, value_input_option="RAW")


# =========================
# HELPER: FORMAT ROLE-GROUPED TABLES
# =========================
def format_grouped_role_table(df, role_col="job"):
    """
    Shows role/location once, blanks it for subsequent rows
    """
    formatted_rows = []

    for role, group in df.groupby(role_col):
        first = True
        for _, row in group.iterrows():
            formatted_rows.append({
                role_col: role if first else "",
                **{k: row[k] for k in df.columns if k != role_col}
            })
            first = False

    return pd.DataFrame(formatted_rows)


# =========================
# LOAD BACKEND METRICS
# =========================
metrics_files = [
    ("Top Companies", "outputs/metrics/top_companies.csv"),
    ("Jobs by Location", "outputs/metrics/jobs_by_location.csv"),
    ("Experience Ranges", "outputs/metrics/experience_ranges.csv"),
    ("Experience Demand (Normalized)", "outputs/metrics/experience_bucket_summary.csv"),
    ("Top Skills", "outputs/metrics/top_skills.csv"),
    ("Role Buckets", "outputs/metrics/role_buckets.csv"),
    ("Skills per Role", "outputs/metrics/skills_for_roles.csv"),
    ("Top Jobs by Location", "outputs/metrics/location_role_skill.csv"),
    ("Avg Experience by Role", "outputs/metrics/avg_exp_by_role.csv"),
]


for title, path in metrics_files:
    if not os.path.exists(path):
        print(f"⚠️ Skipping '{title}' – file not found: {path}")
        continue

    df = pd.read_csv(path)

    if title in ("Skills per Role", "Top Jobs by Location"):
        df = format_grouped_role_table(df, role_col=df.columns[0])

    write_section(title, df)


print("✅ metrics_data sheet overwritten with latest backend metrics")
