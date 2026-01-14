import pandas as pd
import re

# --------------------------------------------------
# CONSTANTS
# --------------------------------------------------
CONSULTANCIES = {
    "Diverse Lynx",
    "Fusion Plus Solutions",
    "Tekpillar",
    "Growel Softech",
    "Varite",
    "Best Infosystems Ltd"
}

LOCATION_PATTERNS = {
    r"bangalore|bengaluru|bangalore rural": "Bengaluru",
    r"hyderabad|secunderabad": "Hyderabad/Secunderabad",
    r"chennai": "Chennai",
    r"pune": "Pune",
    r"mumbai": "Mumbai",
    r"gurgaon|gurugram": "Gurugram",
    r"noida": "Noida",
    r"new delhi|delhi\s*/\s*ncr": "New Delhi",
    r"vadodara|baroda": "Vadodara/ Baroda",
    r"ahmedabad": "Ahmedabad",
    r"jaipur": "Jaipur",
    r"kochi|cochin": "Kochi/ Cochin",
    r"coimbatore": "Coimbatore",
    r"kolkata": "Kolkata",
    r"mohali": "Mohali",
    r"remote": "Remote"
}

TEXT_COLUMNS = [
    "job_title",
    "company_name",
    "location",
    "skills",
    "job_description",
    "job_url",
    "job_type"
]

# --------------------------------------------------
# ROLE BUCKETING
# --------------------------------------------------
ROLE_MAP = {
    "Backend Developer": [
        "java developer", "python developer", "backend",
        "software engineer", "dot net"
    ],
    "Full Stack Developer": ["full stack", "fullstack"],
    "Data Roles": [
        "data analyst", "data scientist", "data engineer",
        "ml engineer", "ai engineer"
    ],
    "Cloud Engineer": [
        "cloud engineer", "site reliability engineer"
    ],
    "Front End Developer": [
        "frontend", "ui developer", "react", "angular"
    ],
    "Testing / QA": [
        "qa engineer", "test engineer", "automation tester"
    ],
    "Mobile Developer": [
        "android developer", "ios developer",
        "flutter", "react native"
    ],
    "DevOps": ["devops"],
    "Tech Leadership": [
        "architect", "engineering manager",
        "delivery manager", "project manager"
    ]
}

def bucket_role(title: str) -> str:
    title = str(title).lower()
    for role, keys in ROLE_MAP.items():
        if any(k in title for k in keys):
            return role
    return "Other"

# --------------------------------------------------
# EXPERIENCE HELPERS
# --------------------------------------------------
def extract_experience(exp: str):
    match = re.search(r"(\d+)\s*-\s*(\d+)", str(exp))
    if match:
        return int(match.group(1)), int(match.group(2))
    return None, None


def bucket_experience(min_exp):
    if min_exp is None:
        return "Unknown"
    if min_exp < 5:
        return "0–5 yrs"
    if min_exp < 10:
        return "5–10 yrs"
    if min_exp < 15:
        return "10–15 yrs"
    if min_exp < 20:
        return "15–20 yrs"
    return "20+ yrs"


# --------------------------------------------------
# LOCATION NORMALIZATION
# --------------------------------------------------
def normalize_location(loc: str) -> str:
    if pd.isna(loc):
        return ""

    loc = str(loc).lower()
    loc = re.sub(r"hybrid\s*-\s*", "", loc)

    for pattern, city in LOCATION_PATTERNS.items():
        if re.search(pattern, loc):
            return city

    return loc.title()


# --------------------------------------------------
# MAIN CLEANING FUNCTION
# --------------------------------------------------
def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    # ------------------------------
    # DEDUPLICATION
    # ------------------------------
    if "job_id" in df.columns:
        df.drop_duplicates(subset=["job_id"], inplace=True)
    else:
        df.drop_duplicates(inplace=True)

    # ------------------------------
    # SAFE TEXT COLUMN HANDLING
    # ------------------------------
    for col in TEXT_COLUMNS:
        if col in df.columns:
            df[col] = df[col].astype(str)
            df[col] = df[col].replace("nan", "", regex=False)
            df[col] = df[col].str.strip()

    # ------------------------------
    # LOCATION NORMALIZATION
    # ------------------------------
    if "location" in df.columns:
        df["location"] = df["location"].apply(normalize_location)

    # ------------------------------
    # SKILLS NORMALIZATION
    # ------------------------------
    if "skills" in df.columns:
        df["skills"] = (
            df["skills"]
            .str.lower()
            .str.replace("|", ",", regex=False)
            .str.replace(";", ",", regex=False)
        )

    # ------------------------------
    # REMOVE CONSULTANCIES
    # ------------------------------
    if "company_name" in df.columns:
        df = df[~df["company_name"].isin(CONSULTANCIES)]

    # ------------------------------
    # EXPERIENCE FILTERING + FEATURES
    # ------------------------------
    if "experience" in df.columns:
        df = df[
            df["experience"]
            .astype(str)
            .str.contains(r"\d+\s*-\s*\d+", regex=True)
        ]

        df[["min_experience", "max_experience"]] = (
            df["experience"]
            .apply(lambda x: pd.Series(extract_experience(x)))
        )

        df["experience_bucket"] = df["min_experience"].apply(bucket_experience)

    # ------------------------------
    # ROLE BUCKETING
    # ------------------------------
    if "job_title" in df.columns:
        df["job_role"] = df["job_title"].apply(bucket_role)

    # ------------------------------
    # FINAL JD SAFETY
    # ------------------------------
    if "job_description" in df.columns:
        df["job_description"] = df["job_description"].fillna("")

    return df.reset_index(drop=True)
