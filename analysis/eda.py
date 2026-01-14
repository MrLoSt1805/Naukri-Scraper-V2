import pandas as pd
from collections import Counter, defaultdict

IGNORE_SKILLS = {
    "and", "or", "of", "in", "to", "with",
    "senior", "management", "development",
    "technology", "consulting", "data", "it"
}

# --------------------------------------------------
# MAIN EDA FUNCTION
# --------------------------------------------------
def perform_eda(df: pd.DataFrame) -> dict:
    # SAFETY ASSERTS
    assert "experience_bucket" in df.columns
    assert "min_experience" in df.columns
    assert "job_role" in df.columns

    stats = {}
    df = df.copy()

    # ------------------------------
    # BASIC COUNTS
    # ------------------------------
    stats["total_jobs"] = len(df)

    # ------------------------------
    # JOB ROLES
    # ------------------------------
    stats["job_roles"] = df["job_role"].value_counts().to_dict()

    # ------------------------------
    # LOCATION & COMPANY
    # ------------------------------
    stats["jobs_by_location"] = df["location"].value_counts().to_dict()
    stats["top_companies"] = df["company"].value_counts().to_dict()

    # ------------------------------
    # EXPERIENCE DISTRIBUTION
    # ------------------------------
    stats["experience_buckets"] = (
        df["experience_bucket"]
        .value_counts()
        .reindex(
            ["0–5 yrs", "5–10 yrs", "10–15 yrs", "15–20 yrs", "20+ yrs"],
            fill_value=0
        )
        .to_dict()
    )

    # ------------------------------
    # EXPERIENCE STATS
    # ------------------------------
    stats["experience_stats"] = {
        "min_exp_avg": round(df["min_experience"].mean(), 2),
        "max_exp_avg": round(df["max_experience"].mean(), 2)
    }

    # ------------------------------
    # SKILL ANALYSIS
    # ------------------------------
    all_skills = []
    role_skill_map = defaultdict(list)

    for _, row in df.iterrows():
        for skill in row["skills"].split(","):
            skill = skill.strip()
            if skill and skill not in IGNORE_SKILLS:
                all_skills.append(skill)
                role_skill_map[row["job_role"]].append(skill)

    stats["top_skills"] = Counter(all_skills).most_common(20)

    stats["skills_by_role"] = {
        role: Counter(skills).most_common(10)
        for role, skills in role_skill_map.items()
    }

    # ------------------------------
    # ROLE × EXPERIENCE
    # ------------------------------
    stats["avg_experience_by_role"] = (
        df.groupby("job_role")["min_experience"]
        .mean()
        .round(2)
        .dropna()
        .to_dict()
    )

    return stats
