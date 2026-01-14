# config/settings.py
# ==================================================
# OPTION 1: NO-COST PERFORMANCE OPTIMIZATION
# Target: ~18–20 hours for 100k jobs
# ==================================================

# ---------- SEARCH / API ----------
SEARCH_PAGE_SIZE = 20          # Naukri default
HTTP_TIMEOUT = 30
MAX_RETRIES = 3

# ---------- BROWSERS ----------
# Two browsers on same IP (CPU parallelism)
LISTING_BROWSER_COUNT = 1      # SRP + JSON
FALLBACK_BROWSER_COUNT = 1     # JD pages only

# ---------- WORKERS ----------
API_WORKERS = 2                # API-first workers
FALLBACK_WORKERS = 2           # Browser fallback workers

# ---------- DELAYS (SAFE BUT FAST) ----------
REQUEST_DELAY_MIN = 0.05
REQUEST_DELAY_MAX = 0.15

PAGE_WAIT_MS = 5000             # was 8000
FALLBACK_WAIT_MS = 1200         # was 2000

# ---------- CSV ----------
CSV_BUFFER_SIZE = 500           # flush every 500 rows
CSV_FILE = "data/naukri_jobs.csv"
