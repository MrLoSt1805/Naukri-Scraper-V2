import pandas as pd

ROLE_BUCKETS = {
    "Backend developer": ["backend", "java", "spring", "api"],
    "Front End developer": ["frontend", "react", "angular", "ui"],
    "Full stack developer": ["full stack", "fullstack"],
    "Data Roles (Analyst, Scientist, Engineer)": ["data analyst", "data scientist", "data engineer"],
    "Testing/QA": ["qa", "testing", "test engineer"],
    "Mobile": ["android", "ios", "mobile"],
    "Tech Leadership roles": ["lead", "manager", "architect", "head"],
    "Tech Support": ["support", "service desk"],
    "ERP/EAI/TSM/CRM": ["sap", "oracle", "crm", "erp"],
    "Cloud Engineer": ["cloud", "aws", "azure", "gcp"],
    "Networking": ["network"],
    "DevOps Engineer": ["devops", "ci/cd", "docker", "kubernetes"],
}

def bucket_roles(df: pd.DataFrame):
    df = df.copy()
    df["role_lower"] = df["role_title"].str.lower().fillna("")

    rows = []

    total = len(df)

    for bucket, keywords in ROLE_BUCKETS.items():
        mask = df["role_lower"].apply(
            lambda x: any(k in x for k in keywords)
        )
        count = mask.sum()

        rows.append({
            "title": bucket,
            "count": count,
            "percentage": (count / total) * 100
        })

    out = pd.DataFrame(rows).sort_values("count", ascending=False)
    out.reset_index(drop=True, inplace=True)

    return out
