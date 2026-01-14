import pandas as pd
import re

def parse_experience_range(exp):
    """
    Converts experience strings like:
    '3-6yrs', '5+ yrs', '10 yrs', '0-2 years'
    into (min_exp, max_exp)
    """
    if pd.isna(exp):
        return None, None

    exp = exp.lower().strip()

    # 5+ yrs
    plus_match = re.search(r"(\d+)\s*\+", exp)
    if plus_match:
        min_exp = int(plus_match.group(1))
        return min_exp, min_exp + 5  # conservative cap

    # 3-6 yrs
    range_match = re.search(r"(\d+)\s*-\s*(\d+)", exp)
    if range_match:
        return int(range_match.group(1)), int(range_match.group(2))

    # 10 yrs
    single_match = re.search(r"(\d+)", exp)
    if single_match:
        val = int(single_match.group(1))
        return val, val

    return None, None


def normalize_job_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    # Rename job_title → role_title
    # Standardize column names
    rename_map = {
        "job_title": "role_title",
        "company_name": "company"
    }

    df.rename(
        columns={k: v for k, v in rename_map.items() if k in df.columns},
        inplace=True
    )


    # Parse experience range
    if "experience" in df.columns:
        df[["min_experience", "max_experience"]] = (
            df["experience"]
            .apply(parse_experience_range)
            .apply(pd.Series)
        )

    return df
