from analysis.data_ingestion import load_csv
from analysis.data_cleaning import clean_data

df = clean_data(load_csv("data/naukri_jobs.csv"))
print(df[["experience", "min_experience", "experience_bucket"]].head())
