import pandas as pd


def location_role_skill_metric(df, top_n=5):
    """
    For each location:
    - show top job_role + skill combinations
    - include percentage within that location
    """

    rows = []

    # explode skills
    df_exp = (
        df
        .dropna(subset=["location", "job_role", "skills"])
        .assign(skill=df["skills"].str.split(","))
        .explode("skill")
    )

    df_exp["skill"] = df_exp["skill"].str.strip()

    grouped = (
        df_exp
        .groupby(["location", "job_role", "skill"])
        .size()
        .reset_index(name="count")
    )

    for location, loc_df in grouped.groupby("location"):
        total = loc_df["count"].sum()

        top = (
            loc_df
            .sort_values("count", ascending=False)
            .head(top_n)
        )

        first = True
        for _, r in top.iterrows():
            rows.append({
                "location": location if first else "",
                "job_role_with_skill": f"{r['job_role']} – {r['skill']}",
                "count": r["count"],
                "percentage": (r["count"] / total) * 100
            })
            first = False

    return pd.DataFrame(rows)
