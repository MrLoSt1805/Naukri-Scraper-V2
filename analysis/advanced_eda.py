import pandas as pd
from collections import Counter, defaultdict

# ---------------------------------------------------------
# SKILL BUCKETING (EFFECTIVELY SAME SKILLS)
# ---------------------------------------------------------
SKILL_BUCKETS = {
    "Python": ["python", "python3"],
    "Java": ["java", "spring", "spring boot"],
    "JavaScript": ["javascript", "js"],
    "Frontend": ["html", "css", "react", "angular", "vue", "frontend"],
    "Backend": ["backend", "api", "microservices"],
    "Databases": ["sql", "mysql", "postgresql", "oracle", "mongodb"],
    "Cloud": ["aws", "azure", "gcp", "cloud"],
    "DevOps": ["docker", "kubernetes", "ci/cd", "jenkins"],
    "Data Science": ["machine learning", "ml", "ai", "data science"],
    "Testing": ["selenium", "automation testing", "manual testing", "qa"]
}


def bucket_skill(skill: str) -> str:
    skill = skill.lower().strip()
    for bucket, keywords in SKILL_BUCKETS.items():
        if any(k in skill for k in keywords):
            return bucket
    return skill.title()


def explode_skills(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["skill"] = df["skills"].str.split(",")
    df = df.explode("skill")
    df["skill"] = df["skill"].astype(str).str.strip().str.lower()
    df["skill_bucket"] = df["skill"].apply(bucket_skill)
    return df[df["skill"] != ""]


# ---------------------------------------------------------
# ADVANCED EDA CORE
# ---------------------------------------------------------
def perform_advanced_eda(df: pd.DataFrame) -> dict:
    """
    Performs all advanced analytical computations required
    for deep hiring intelligence insights.
    """
    assert "experience_bucket" in df.columns
    assert "min_experience" in df.columns

    results = {}
    df = df.copy()

    # -----------------------------------------------------
    # PREP
    # -----------------------------------------------------
    skill_df = explode_skills(df)

    # -----------------------------------------------------
    # 1️⃣ SKILL DEMAND % WITHIN CITY
    # -----------------------------------------------------
    city_totals = skill_df.groupby("location")["job_id"].nunique()

    city_skill_counts = (
        skill_df.groupby(["location", "skill_bucket"])["job_id"]
        .nunique()
        .reset_index(name="job_count")
    )

    city_skill_counts["skill_percentage"] = (
        city_skill_counts.apply(
            lambda r: round(
                (r["job_count"] / city_totals[r["location"]]) * 100, 2
            ),
            axis=1
        )
    )

    results["skill_percentage_within_city"] = city_skill_counts.sort_values(
        ["location", "skill_percentage"], ascending=[True, False]
    )

    # -----------------------------------------------------
    # 2️⃣ SKILL BASED EXPERIENCE
    # -----------------------------------------------------
    skill_experience = (
        skill_df.groupby(["experience_bucket", "skill_bucket"])["job_id"]
        .nunique()
        .reset_index(name="job_count")
        .sort_values(["experience_bucket", "job_count"], ascending=False)
    )

    results["skill_based_experience"] = skill_experience

    # -----------------------------------------------------
    # 3️⃣ EXPERIENCE BUCKET WITH MOST JOBS → JOBS & SKILLS
    # -----------------------------------------------------
    dominant_exp_bucket = (
        df["experience_bucket"]
        .value_counts()
        .idxmax()
    )

    dominant_jobs = (
        df[df["experience_bucket"] == dominant_exp_bucket]
        .groupby("job_role")["job_id"]
        .nunique()
        .sort_values(ascending=False)
    )

    dominant_skills = (
        skill_df[skill_df["experience_bucket"] == dominant_exp_bucket]
        .groupby("skill_bucket")["job_id"]
        .nunique()
        .sort_values(ascending=False)
    )

    results["dominant_experience_bucket"] = dominant_exp_bucket
    results["jobs_in_dominant_experience"] = dominant_jobs
    results["skills_in_dominant_experience"] = dominant_skills

    # -----------------------------------------------------
    # 4️⃣ AVERAGE EXPERIENCE PREFERRED PER SKILL
    # -----------------------------------------------------
    avg_exp_per_skill = (
        skill_df.groupby("skill_bucket")["min_experience"]
        .mean()
        .round(2)
        .sort_values()
    )

    results["average_experience_per_skill"] = avg_exp_per_skill

    # -----------------------------------------------------
    # 5️⃣ JOBS POSTED PER LOCATION (DESC)
    # -----------------------------------------------------
    jobs_by_location = (
        df.groupby("location")["job_id"]
        .nunique()
        .sort_values(ascending=False)
    )

    results["jobs_by_location"] = jobs_by_location

    # -----------------------------------------------------
    # 6️⃣ JOBS MOST PREFERRED BASED ON EXPERIENCE
    # -----------------------------------------------------
    jobs_by_experience = (
        df.groupby(["experience_bucket", "job_role"])["job_id"]
        .nunique()
        .sort_values(ascending=False)
    )

    results["jobs_by_experience"] = jobs_by_experience

    # -----------------------------------------------------
    # 7️⃣ MULTI-DIMENSIONAL COMPARISONS
    # -----------------------------------------------------
    results["job_skill_location"] = (
        skill_df.groupby(["job_role", "skill_bucket", "location"])["job_id"]
        .nunique()
        .sort_values(ascending=False)
    )

    results["job_skill_experience"] = (
        skill_df.groupby(["job_role", "skill_bucket", "experience_bucket"])["job_id"]
        .nunique()
        .sort_values(ascending=False)
    )

    # -----------------------------------------------------
    # 8️⃣ NUMERICAL TABLES (POINT 13)
    # -----------------------------------------------------
    results["top_jobs_wrt_skills"] = (
        skill_df.groupby("job_role")["skill_bucket"]
        .nunique()
        .sort_values(ascending=False)
    )

    results["top_skills_wrt_jobs"] = (
        skill_df.groupby("skill_bucket")["job_role"]
        .nunique()
        .sort_values(ascending=False)
    )

    results["top_skills_wrt_location"] = (
        skill_df.groupby("skill_bucket")["location"]
        .nunique()
        .sort_values(ascending=False)
    )

    results["top_locations_wrt_skills"] = (
        skill_df.groupby("location")["skill_bucket"]
        .nunique()
        .sort_values(ascending=False)
    )

    results["top_jobs_wrt_location"] = (
        df.groupby("job_role")["location"]
        .nunique()
        .sort_values(ascending=False)
    )

    return results
