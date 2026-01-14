import pandas as pd

def jobs_by_location(df: pd.DataFrame, top_n=25):
    total_jobs = len(df)

    out = (
        df.groupby("location")
        .size()
        .reset_index(name="count")
        .sort_values("count", ascending=False)
        .head(top_n)
    )

    out["percentage"] = (out["count"] / total_jobs) * 100
    out.reset_index(drop=True, inplace=True)

    return out
