# core/csv_writer.py

import csv
from pathlib import Path
from core.logger import setup_logger

logger = setup_logger("csv_writer")

# ---------------- PATHS ----------------
BASE_DIR = Path(__file__).resolve().parents[1]  # project root
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

DEFAULT_PATH = DATA_DIR / "naukri_jobs.csv"

# ---------------- CSV CONFIG ----------------
CSV_HEADERS = [
    "job_id",
    "job_title",
    "company",
    "location",
    "experience",
    "skills",
    "job_description",
    "job_url",
    "job_type",
]

def save_csv(rows: list, path: Path = DEFAULT_PATH):
    """
    OVERWRITES CSV ON EVERY RUN
    """
    if not rows:
        logger.warning("NO DATA TO WRITE ❌")
        return

    try:
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(
                f,
                fieldnames=CSV_HEADERS,
                extrasaction="ignore"
            )
            writer.writeheader()
            writer.writerows(rows)

        logger.info(
            f"CSV OVERWRITTEN ✔️ rows={len(rows)} | path={path}"
        )

    except Exception as e:
        logger.error(
            f"CSV WRITE FAILED ❌ {e}",
            exc_info=True
        )
