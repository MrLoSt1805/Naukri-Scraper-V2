import os
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import kaleido  # required for image export


OUTPUT_DIR = "outputs/advanced_graphs"
os.makedirs(OUTPUT_DIR, exist_ok=True)


# ---------------------------------------------------------
# HELPER: SAVE FIGURE
# ---------------------------------------------------------
def save_fig(fig, filename, width=1200, height=700):
    path = os.path.join(OUTPUT_DIR, filename)
    fig.write_image(path, width=width, height=height, scale=2)
    return path


# ---------------------------------------------------------
# MAIN VISUAL GENERATOR
# ---------------------------------------------------------
def generate_advanced_visuals(stats: dict, adv: dict) -> dict:
    """
    stats -> output from perform_eda()
    adv   -> output from perform_advanced_eda()

    Returns dict of {visual_name: image_path}
    """

    paths = {}

    # =====================================================
    # 1️⃣ JOBS POSTED PER LOCATION (DESCENDING)
    # =====================================================
    loc_df = adv["jobs_by_location"].reset_index()
    loc_df.columns = ["Location", "Jobs"]

    fig = px.bar(
        loc_df,
        x="Jobs",
        y="Location",
        orientation="h",
        title="Jobs Posted per Location (Descending)"
    )
    paths["jobs_by_location"] = save_fig(fig, "jobs_by_location.png")

    # =====================================================
    # 2️⃣ EXPERIENCE BUCKET DISTRIBUTION
    # =====================================================
    exp_df = (
        pd.Series(stats["experience_buckets"])
        .reset_index(name="Jobs")
        .rename(columns={"index": "Experience"})
    )

    fig = px.bar(
        exp_df,
        x="Jobs",
        y="Experience",
        orientation="h",
        title="Job Distribution by Experience Bucket"
    )
    paths["experience_distribution"] = save_fig(fig, "experience_distribution.png")

    # =====================================================
    # 3️⃣ DOMINANT EXPERIENCE → JOB ROLES
    # =====================================================
    dom_jobs = adv["jobs_in_dominant_experience"].reset_index()
    dom_jobs.columns = ["Job Role", "Jobs"]

    fig = px.bar(
        dom_jobs.head(15),
        x="Jobs",
        y="Job Role",
        orientation="h",
        title=f"Top Jobs in Dominant Experience Bucket ({adv['dominant_experience_bucket']})"
    )
    paths["dominant_exp_jobs"] = save_fig(fig, "dominant_experience_jobs.png")

    # =====================================================
    # 4️⃣ DOMINANT EXPERIENCE → SKILLS
    # =====================================================
    dom_skills = adv["skills_in_dominant_experience"].reset_index()
    dom_skills.columns = ["Skill", "Jobs"]

    fig = px.bar(
        dom_skills.head(15),
        x="Jobs",
        y="Skill",
        orientation="h",
        title=f"Top Skills in Dominant Experience Bucket ({adv['dominant_experience_bucket']})"
    )
    paths["dominant_exp_skills"] = save_fig(fig, "dominant_experience_skills.png")

    # =====================================================
    # 5️⃣ SKILL BASED EXPERIENCE (HEATMAP)
    # =====================================================
    heat_df = adv["skill_based_experience"].pivot(
        index="skill_bucket",
        columns="experience_bucket",
        values="job_count"
    ).fillna(0)

    fig = px.imshow(
        heat_df,
        title="Skill Demand Across Experience Levels",
        aspect="auto"
    )
    paths["skill_vs_experience"] = save_fig(fig, "skill_vs_experience_heatmap.png")

    # =====================================================
    # 6️⃣ AVG EXPERIENCE PREFERRED PER SKILL
    # =====================================================
    avg_exp = adv["average_experience_per_skill"].reset_index()
    avg_exp.columns = ["Skill", "Avg Experience"]

    fig = px.bar(
        avg_exp.head(20),
        x="Avg Experience",
        y="Skill",
        orientation="h",
        title="Average Experience Preferred per Skill"
    )
    paths["avg_experience_skill"] = save_fig(fig, "avg_experience_per_skill.png")

    # =====================================================
    # 7️⃣ SKILL DEMAND % WITHIN CITY (STACKED BAR)
    # =====================================================
    city_skill = adv["skill_percentage_within_city"]

    fig = px.bar(
        city_skill,
        x="skill_percentage",
        y="location",
        color="skill_bucket",
        orientation="h",
        title="Skill Demand Percentage Within Each City",
        labels={"skill_percentage": "% of Jobs"}
    )
    paths["skill_percentage_city"] = save_fig(fig, "skill_percentage_within_city.png", height=900)

    # =====================================================
    # 8️⃣ JOB × EXPERIENCE (SUBPLOT)
    # =====================================================
    job_exp = adv["jobs_by_experience"].reset_index()
    job_exp.columns = ["Experience", "Job Role", "Jobs"]

    fig = px.bar(
        job_exp.head(20),
        x="Jobs",
        y="Job Role",
        color="Experience",
        orientation="h",
        title="Top Jobs by Experience Level"
    )
    paths["job_vs_experience"] = save_fig(fig, "job_vs_experience.png")

    # =====================================================
    # 9️⃣ JOB → SKILL SUNBURST
    # =====================================================
    sun_df = adv["job_skill_experience"].reset_index()
    sun_df.columns = ["Job Role", "Skill", "Experience", "Jobs"]

    fig = px.sunburst(
        sun_df.head(300),
        path=["Job Role", "Skill", "Experience"],
        values="Jobs",
        title="Job → Skill → Experience Relationship"
    )
    paths["sunburst_job_skill_exp"] = save_fig(fig, "job_skill_experience_sunburst.png", height=900)

    # =====================================================
    # 🔟 NUMERICAL COMPARISON VISUALS (POINT 13)
    # =====================================================
    comparisons = {
        "top_jobs_wrt_skills": "Top Jobs wrt Skills",
        "top_skills_wrt_jobs": "Top Skills wrt Jobs",
        "top_skills_wrt_location": "Top Skills wrt Locations",
        "top_locations_wrt_skills": "Top Locations wrt Skills",
        "top_jobs_wrt_location": "Top Jobs wrt Locations"
    }

    for key, title in comparisons.items():
        df = adv[key].reset_index()
        df.columns = ["Entity", "Count"]

        fig = px.bar(
            df.head(15),
            x="Count",
            y="Entity",
            orientation="h",
            title=title
        )
        paths[key] = save_fig(fig, f"{key}.png")

    return paths
