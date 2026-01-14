import pandas as pd


def experience_bucket_summary(df: pd.DataFrame):
    """
    Creates normalized experience demand buckets:
    0–2, 3–5, 6–10, 10+ years
    """

    df = df.dropna(subset=["min_experience"])

    def bucketize(exp):
        if exp <= 2:
            return "0–2 yrs"
        elif exp <= 5:
            return "3–5 yrs"
        elif exp <= 10:
            return "6–10 yrs"
        else:
            return "10+ yrs"

    df["experience_bucket_norm"] = df["min_experience"].apply(bucketize)

    out = (
        df.groupby("experience_bucket_norm")
          .size()
          .reset_index(name="count")
          .sort_values("count", ascending=False)
    )

    # ✅ Percentage (THIS IS WHERE IT IS ADDED)
    total = out["count"].sum()
    out["percentage"] = (out["count"] / total) * 100

    return out
