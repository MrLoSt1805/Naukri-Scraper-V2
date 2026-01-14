import pandas as pd
import os

COLUMN_ALIASES = {
    "company": "company_name",
    "title": "job_title"
}

REQUIRED_COLUMNS = [
    "job_id",
    "job_title",
    "company_name",
    "location",
    "experience",
    "skills",
    "job_description",
    "job_url",
    "job_type"
]


def load_csv(csv_path: str) -> pd.DataFrame:
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"CSV not found: {csv_path}")

    df = pd.read_csv(csv_path)

    # Normalize column names
    df.columns = [c.strip().lower() for c in df.columns]

    # Apply aliases
    df = df.rename(columns=COLUMN_ALIASES)

    # Validate schema
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(
            f"Missing required columns: {missing}\n"
            f"Available columns: {list(df.columns)}"
        )

    return df
