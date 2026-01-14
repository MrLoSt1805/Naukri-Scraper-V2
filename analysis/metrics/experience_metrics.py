import pandas as pd


def experience_range_counts(df: pd.DataFrame):
    # Ignore rows without experience
    df = df.dropna(subset=["min_experience", "max_experience"])

    df["exp_range"] = (
        df["min_experience"].astype(int).astype(str)
        + "-"
        + df["max_experience"].astype(int).astype(str)
        + " Yrs"
    )

    total = len(df)

    out = (
        df.groupby("exp_range")
        .size()
        .reset_index(name="count")
        .sort_values("count", ascending=False)
    )

    out["percentage"] = (out["count"] / total) * 100
    out.reset_index(drop=True, inplace=True)

    return out


def avg_min_exp_by_role(df: pd.DataFrame, role_keywords: dict):
    df = df.dropna(subset=["min_experience"]).copy()
    df["role_lower"] = df["role_title"].str.lower()

    rows = []

    for role, keywords in role_keywords.items():
        subset = df[
            df["role_lower"].apply(lambda x: any(k in x for k in keywords))
        ]

        if not subset.empty:
            rows.append({
                "role": role,
                "avg_experience": round(subset["min_experience"].mean(), 2)
            })

    out = (
        pd.DataFrame(rows)
        .sort_values("avg_experience", ascending=False)
        .reset_index(drop=True)
    )

    return out
