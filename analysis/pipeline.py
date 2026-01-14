# import os
# import time
# import logging
# from pathlib import Path

# from analysis.data_ingestion import load_csv
# from analysis.data_cleaning import clean_data
# from analysis.preprocessing.normalize_columns import normalize_job_dataframe

# # BASIC EDA
# from analysis.eda import perform_eda
# from analysis.visualization import generate_graphs

# # ADVANCED EDA + VISUALS
# from analysis.advanced_eda import perform_advanced_eda
# from analysis.advanced_visualizations import generate_advanced_visuals

# # METRICS
# from analysis.metrics.company_metrics import top_companies
# from analysis.metrics.location_metrics import jobs_by_location
# from analysis.metrics.experience_metrics import (
#     experience_range_counts,
#     avg_min_exp_by_role
# )
# from analysis.metrics.skill_metrics import top_skills
# from analysis.metrics.role_bucket_metrics import bucket_roles, ROLE_BUCKETS
# from analysis.metrics.role_skill_metrics import skills_for_roles
# from analysis.metrics.location_role_skill import location_role_skill_metric
# from analysis.metrics.experience_bucket_summary import experience_bucket_summary

# # REPORTING
# from analysis.gemini_analysis import run_gemini_analysis
# from analysis.report_structurer import structure_report
# from pdf.pdf_generator import generate_pdf


# BASE_DIR = Path(__file__).resolve().parents[1]
# DATA_DIR = BASE_DIR / "data"
# DATA_DIR.mkdir(exist_ok=True)


# def run_analysis_pipeline(csv_path: str) -> dict:
#     timings = {}
#     logging.info("ANALYSIS PIPELINE STARTED")
#     pipeline_start = time.perf_counter()

#     # -------------------------------------------------
#     # 1️⃣ LOAD RAW CSV (DO NOT MODIFY)
#     # -------------------------------------------------
#     raw_df = load_csv(csv_path)
#     logging.info(f"RAW CSV LOADED | rows={len(raw_df)}")

#     # -------------------------------------------------
#     # 2️⃣ CLEAN + NORMALIZE (IN-MEMORY ONLY)
#     # -------------------------------------------------
#     cleaned_df = clean_data(raw_df)
#     normalized_df = normalize_job_dataframe(cleaned_df)

#     logging.info(
#         f"CLEANED DATASET | rows={len(normalized_df)}"
#     )

#     # -------------------------------------------------
#     # 3️⃣ SAVE CLEANED COPY (SEPARATE FILE)
#     # -------------------------------------------------
#     cleaned_csv_path = DATA_DIR / "naukri_jobs_cleaned.csv"
#     normalized_df.to_csv(cleaned_csv_path, index=False)

#     logging.info(
#         f"CLEANED CSV SAVED → {cleaned_csv_path}"
#     )

#     # -------------------------------------------------
#     # 4️⃣ METRICS OUTPUT DIR
#     # -------------------------------------------------
#     os.makedirs("outputs/metrics", exist_ok=True)

#     # -------------------------------------------------
#     # 5️⃣ METRICS GENERATION
#     # -------------------------------------------------
#     metrics_start = time.perf_counter()

#     top_companies(normalized_df).to_csv(
#         "outputs/metrics/top_companies.csv",
#         index=False
#     )
#     jobs_by_location(normalized_df).to_csv(
#         "outputs/metrics/jobs_by_location.csv",
#         index=False
#     )
#     experience_range_counts(normalized_df).to_csv(
#         "outputs/metrics/experience_ranges.csv",
#         index=False
#     )
#     experience_bucket_summary(normalized_df).to_csv(
#         "outputs/metrics/experience_bucket_summary.csv",
#         index=False
#     )
#     top_skills(normalized_df).to_csv(
#         "outputs/metrics/top_skills.csv",
#         index=False
#     )
#     bucket_roles(normalized_df).to_csv(
#         "outputs/metrics/role_buckets.csv",
#         index=False
#     )
#     skills_for_roles(
#         normalized_df,
#         ROLE_BUCKETS
#     ).to_csv(
#         "outputs/metrics/skills_for_roles.csv",
#         index=False
#     )
#     avg_min_exp_by_role(
#         normalized_df,
#         ROLE_BUCKETS
#     ).to_csv(
#         "outputs/metrics/avg_exp_by_role.csv",
#         index=False
#     )
#     location_role_skill_metric(
#         normalized_df
#     ).to_csv(
#         "outputs/metrics/location_role_skill.csv",
#         index=False
#     )

#     timings["metrics_seconds"] = int(
#         time.perf_counter() - metrics_start
#     )

#     # -------------------------------------------------
#     # 6️⃣ EDA
#     # -------------------------------------------------
#     eda_start = time.perf_counter()
#     basic_stats = perform_eda(normalized_df)
#     basic_graphs = generate_graphs(basic_stats)
#     timings["basic_eda_seconds"] = int(
#         time.perf_counter() - eda_start
#     )

#     adv_start = time.perf_counter()
#     advanced_stats = perform_advanced_eda(normalized_df)
#     advanced_graphs = generate_advanced_visuals(
#         basic_stats,
#         advanced_stats
#     )
#     timings["advanced_eda_seconds"] = int(
#         time.perf_counter() - adv_start
#     )

#     # -------------------------------------------------
#     # 7️⃣ GEMINI + PDF
#     # -------------------------------------------------
#     all_stats = {**basic_stats, **advanced_stats}
#     all_graphs = {**basic_graphs, **advanced_graphs}

#     gemini_start = time.perf_counter()
#     gemini_text = run_gemini_analysis(all_stats)
#     report_sections = structure_report(gemini_text, all_stats)
#     timings["gemini_seconds"] = int(
#         time.perf_counter() - gemini_start
#     )

#     pdf_start = time.perf_counter()
#     pdf_path = generate_pdf(
#         report_sections,
#         all_graphs,
#         all_stats
#     )
#     timings["pdf_seconds"] = int(
#         time.perf_counter() - pdf_start
#     )

#     timings["analysis_seconds"] = (
#         timings["basic_eda_seconds"]
#         + timings["advanced_eda_seconds"]
#         + timings["gemini_seconds"]
#     )

#     timings["total_pipeline_seconds"] = int(
#         time.perf_counter() - pipeline_start
#     )

#     logging.info(f"PDF REPORT GENERATED → {pdf_path}")
#     logging.info(f"PIPELINE COMPLETED IN {timings['total_pipeline_seconds']}s")

#     return timings






import os
import time
import logging
from pathlib import Path
import pandas as pd

from analysis.data_ingestion import load_csv
from analysis.data_cleaning import clean_data
from analysis.preprocessing.normalize_columns import normalize_job_dataframe

# BASIC EDA (PDF only)
from analysis.eda import perform_eda
from analysis.visualization import generate_graphs

# ADVANCED EDA (PDF only)
from analysis.advanced_eda import perform_advanced_eda, bucket_skill
from analysis.advanced_visualizations import generate_advanced_visuals

# REPORTING
from analysis.gemini_analysis import run_gemini_analysis
from analysis.report_structurer import structure_report
from pdf.pdf_generator import generate_pdf


# -------------------------------------------------
# PATHS
# -------------------------------------------------
BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "outputs"
DATA_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)


# -------------------------------------------------
# 🔥 EXPLODE SKILLS FOR LOOKER
# -------------------------------------------------
def explode_skills_for_looker(df: pd.DataFrame) -> pd.DataFrame:
    """
    Converts:
    1 row = 1 job
    →
    N rows = job × skill_bucket
    """
    df = df.copy()

    df["skill"] = df["skills"].str.split(",")
    df = df.explode("skill")

    df["skill"] = (
        df["skill"]
        .astype(str)
        .str.strip()
        .str.lower()
    )

    df = df[df["skill"] != ""]

    df["skill_bucket"] = df["skill"].apply(bucket_skill)

    return df.reset_index(drop=True)


# -------------------------------------------------
# MAIN PIPELINE
# -------------------------------------------------
def run_analysis_pipeline(csv_path: str) -> dict:
    timings = {}
    pipeline_start = time.perf_counter()

    logging.info("🚀 ANALYSIS PIPELINE STARTED")

    # -------------------------------------------------
    # 1️⃣ LOAD RAW CSV
    # -------------------------------------------------
    raw_df = load_csv(csv_path)
    logging.info(f"RAW CSV LOADED | rows={len(raw_df)}")

    # -------------------------------------------------
    # 2️⃣ CLEAN + NORMALIZE (IN MEMORY)
    # -------------------------------------------------
    cleaned_df = clean_data(raw_df)
    normalized_df = normalize_job_dataframe(cleaned_df)

    logging.info(f"CLEANED DATASET | rows={len(normalized_df)}")

    # -------------------------------------------------
    # 3️⃣ ADD TIME DIMENSIONS (CRITICAL FOR LOOKER)
    # -------------------------------------------------
    scrape_date = pd.Timestamp.today().normalize()
    scrape_month = scrape_date.strftime("%Y_%m")

    normalized_df["scrape_date"] = scrape_date
    normalized_df["scrape_month"] = scrape_month

    # -------------------------------------------------
    # 4️⃣ SAVE CLEANED JOB-LEVEL DATA (OPTIONAL)
    # -------------------------------------------------
    cleaned_csv_path = DATA_DIR / "naukri_jobs_cleaned.csv"
    normalized_df.to_csv(cleaned_csv_path, index=False)

    logging.info(f"CLEANED CSV SAVED → {cleaned_csv_path}")

    # -------------------------------------------------
    # 5️⃣ CREATE LOOKER MASTER (JOB × SKILL)
    # -------------------------------------------------
    looker_df = explode_skills_for_looker(normalized_df)

    master_path = DATA_DIR / "master_all.csv"
    looker_df.to_csv(master_path, index=False)

    logging.info(f"✅ LOOKER MASTER CREATED → {master_path}")
    logging.info(f"LOOKER ROWS (job × skill): {len(looker_df)}")

    # -------------------------------------------------
    # 6️⃣ BASIC EDA (PDF ONLY)
    # -------------------------------------------------
    eda_start = time.perf_counter()
    basic_stats = perform_eda(normalized_df)
    basic_graphs = generate_graphs(basic_stats)

    timings["basic_eda_seconds"] = int(
        time.perf_counter() - eda_start
    )

    # -------------------------------------------------
    # 7️⃣ ADVANCED EDA (PDF ONLY)
    # -------------------------------------------------
    adv_start = time.perf_counter()
    advanced_stats = perform_advanced_eda(normalized_df)
    advanced_graphs = generate_advanced_visuals(
        basic_stats,
        advanced_stats
    )

    timings["advanced_eda_seconds"] = int(
        time.perf_counter() - adv_start
    )

    # -------------------------------------------------
    # 8️⃣ GEMINI + PDF
    # -------------------------------------------------
    all_stats = {**basic_stats, **advanced_stats}
    all_graphs = {**basic_graphs, **advanced_graphs}

    gemini_start = time.perf_counter()
    gemini_text = run_gemini_analysis(all_stats)
    report_sections = structure_report(gemini_text, all_stats)

    timings["gemini_seconds"] = int(
        time.perf_counter() - gemini_start
    )

    pdf_start = time.perf_counter()
    pdf_path = generate_pdf(
        report_sections,
        all_graphs,
        all_stats
    )

    timings["pdf_seconds"] = int(
        time.perf_counter() - pdf_start
    )

    # -------------------------------------------------
    # ✅ TOTALS
    # -------------------------------------------------
    timings["analysis_seconds"] = (
        timings["basic_eda_seconds"]
        + timings["advanced_eda_seconds"]
        + timings["gemini_seconds"]
    )

    timings["total_pipeline_seconds"] = int(
        time.perf_counter() - pipeline_start
    )

    logging.info(f"📄 PDF GENERATED → {pdf_path}")
    logging.info(f"🏁 PIPELINE COMPLETED IN {timings['total_pipeline_seconds']}s")

    return timings


# -------------------------------------------------
# ENTRY POINT
# -------------------------------------------------
if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s"
    )

    run_analysis_pipeline("data/naukri_jobs.csv")
