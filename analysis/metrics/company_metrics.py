import pandas as pd

def top_companies(df: pd.DataFrame, top_n=25):
    total_jobs = len(df)

    out = (
        df.groupby("company")
        .size()
        .reset_index(name="count")
        .sort_values("count", ascending=False)
        .head(top_n)
    )

    out["percentage"] = (out["count"] / total_jobs) * 100
    out.reset_index(drop=True, inplace=True)

    return out
