import pandas as pd
from collections import Counter

def skills_for_roles(df: pd.DataFrame, role_keywords: dict, top_n=10):
    df = df.copy()
    df["role_lower"] = df["role_title"].str.lower()

    output = []

    for role, keywords in role_keywords.items():
        role_df = df[
            df["role_lower"].apply(lambda x: any(k in x for k in keywords))
        ]

        skills = (
            role_df["skills"]
            .dropna()
            .str.lower()
            .str.split(",")
            .explode()
            .str.strip()
        )

        counter = Counter(skills)

        for skill, count in counter.most_common(top_n):
            output.append({
                "job": role,
                "skill": skill,
                "count": count
            })

    return pd.DataFrame(output)
