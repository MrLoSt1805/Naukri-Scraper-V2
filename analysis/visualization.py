import os
import matplotlib.pyplot as plt

OUTPUT_DIR = "outputs/graphs"


def generate_graphs(stats: dict) -> dict:

    assert "jobs_by_location" in stats, "jobs_by_location missing from stats"

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    paths = {}

    def save_barh(title, labels, values, filename, xlabel):
        plt.figure(figsize=(10, 6))
        plt.barh(labels[::-1], values[::-1])
        plt.title(title)
        plt.xlabel(xlabel)
        path = f"{OUTPUT_DIR}/{filename}"
        plt.tight_layout()
        plt.savefig(path)
        plt.close()
        return path

    # Skills
    skills, counts = zip(*stats["top_skills"])
    paths["skills"] = save_barh(
        "Top In-Demand Skills", skills, counts, "top_skills.png", "Job Count"
    )

    # Companies
    paths["companies"] = save_barh(
        "Top Hiring Companies",
        list(stats["top_companies"].keys())[:15],
        list(stats["top_companies"].values())[:15],
        "top_companies.png",
        "Job Count"
    )

    # Locations
    paths["locations"] = save_barh(
        "Top Hiring Locations",
        list(stats["jobs_by_location"].keys())[:15],
        list(stats["jobs_by_location"].values())[:15],
        "locations.png",
        "Job Count"
    )


    # Job roles
    paths["roles"] = save_barh(
        "Job Role Distribution",
        list(stats["job_roles"].keys()),
        list(stats["job_roles"].values()),
        "job_roles.png",
        "Job Count"
    )

    # Experience buckets
    paths["experience_buckets"] = save_barh(
        "Experience Level Demand (Bucketed)",
        list(stats["experience_buckets"].keys()),
        list(stats["experience_buckets"].values()),
        "experience_buckets.png",
        "Job Count"
    )

    # Avg experience by role
    paths["avg_exp_role"] = save_barh(
        "Average Minimum Experience by Role",
        list(stats["avg_experience_by_role"].keys()),
        list(stats["avg_experience_by_role"].values()),
        "avg_experience_by_role.png",
        "Years"
    )

    return paths
