
import pandas as pd
import ast
from pathlib import Path

# Project paths
BASE = Path(__file__).resolve().parents[1]
DATA = BASE / "data" / "processed"

# Skill alias dictionary
SKILL_ALIASES = {
    "ml": "machine learning","machine-learning": "machine learning","js": "javascript","javascript programming": "javascript","react.js": "react","reactjs": "react","sklearn": "scikit-learn","scikit learn": "scikit-learn","py": "python","python programming": "python","powerbi": "power bi","nodejs": "node.js","amazon web services": "aws","google cloud platform": "google cloud"
}

# Convert saved skill values into a list
def parse_skills(value):
    if isinstance(value, list):
        return value

    if pd.isna(value):
        return []

    try:
        result = ast.literal_eval(str(value))

        if isinstance(result, list):
            return result

    except (ValueError, SyntaxError):
        pass

    return [skill.strip() for skill in str(value).split(",") if skill.strip()]

# Standardize skill names
def standardize_skills(skill_list):
    standardized = []

    for skill in skill_list:
        skill = str(skill).strip().lower()

        skill = SKILL_ALIASES.get(skill, skill)

        if skill and skill not in standardized:
            standardized.append(skill)

    return standardized

# Files to process
files = ["resumes_with_skills.csv","linkedin_jobs_with_skills.csv","role_radar_jobs_with_skills.csv"]

for file in files:

    file_path = DATA / file

    if not file_path.exists():
        print("File not found:", file)
        continue

    df = pd.read_csv(file_path)

    if "extracted_skills" not in df.columns:
        print("Skill column missing:", file)
        continue

    df["extracted_skills"] = df["extracted_skills"].apply(parse_skills)

    df["standardized_skills"] = (
        df["extracted_skills"].apply(standardize_skills)
    )

    output_name = file.replace(
        "_with_skills.csv",
        "_standardized.csv"
    )

    df.to_csv(DATA / output_name, index=False)

    print("Processed:", output_name)

