import pandas as pd
import re
from pathlib import Path

# file paths
BASE = Path(__file__).resolve().parents[1]
DATA = BASE / "data" / "processed"


# extract skills
SKILLS = ["python", "java", "c++", "sql", "html", "css", "javascript", "react", "node.js", "flask", "django","machine learning", "deep learning", "data science", "pandas", "numpy", "scikit-learn", "tensorflow","pytorch", "aws", "azure", "docker", "kubernetes","linux", "git", "github", "excel", "power bi","tableau", "mongodb", "mysql", "postgresql","nlp", "computer vision", "communication","leadership", "problem solving"
]

pattern = re.compile( r"(?<![a-z0-9_])(" +"|".join(re.escape(skill) for skill in sorted(SKILLS, key=len, reverse=True)) +r")(?![a-z0-9_])",
    re.IGNORECASE)

def extract_skills(text):
    if pd.isna(text):
        return ""

    return ",".join(sorted(set(match.lower() for match in pattern.findall(str(text)))))


# LinkedIn job dataset
jobs = pd.read_csv(DATA / "linkedin_jobs_cleaned.csv")

jobs["extracted_skills"] = jobs["description"].fillna("").apply(extract_skills)

jobs["required_skills"] = jobs["required_skills"].fillna("")

jobs["all_skills"] = jobs.apply(
    lambda row: ",".join(sorted(set(
        row["required_skills"].split(",") +
        row["extracted_skills"].split(",")
    ) - {""})),
    axis=1
)

jobs.to_csv(DATA / "linkedin_jobs_with_skills.csv", index=False)


# Role Radar job dataset
role_jobs = pd.read_csv(DATA / "role_radar_jobs_cleaned.csv")

role_jobs["extracted_skills"] = role_jobs["description"].fillna("").apply(extract_skills)

role_jobs["all_skills"] = role_jobs["extracted_skills"]

role_jobs.to_csv(DATA / "role_radar_jobs_with_skills.csv", index=False)


print("LinkedIn job skills extracted:", len(jobs))
print("Role Radar job skills extracted:", len(role_jobs))
