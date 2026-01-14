import pandas as pd
from collections import Counter

def top_skills(df: pd.DataFrame, top_n=20):
    skills = (
        df["skills"]
        .dropna()
        .str.lower()
        .str.split(",")
        .explode()
        .str.strip()
    )

    counter = Counter(skills)

    out = (
        pd.DataFrame(counter.items(), columns=["skill", "count"])
        .sort_values("count", ascending=False)
        .head(top_n)
        .reset_index(drop=True)
    )

    return out
