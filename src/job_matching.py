import pandas as pd
import ast
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
DATA = BASE / "data" / "processed"


# convert csv string into list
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

    return [skill.strip().lower() for skill in str(value).split(",") if skill.strip()]


# Matching score
def calculate_match(student_skills, job_skills):
    student_skills = set(student_skills)
    job_skills = set(job_skills)

    if not job_skills:
        return 0, [], []

    common_skills = student_skills.intersection(job_skills)
    missing_skills = job_skills - student_skills

    score = (len(common_skills) / len(job_skills)) * 100

    return round(score, 2), sorted(common_skills), sorted(missing_skills)


resumes = pd.read_csv(DATA / "resumes_standardized.csv")
jobs = pd.read_csv(DATA / "linkedin_jobs_standardized.csv")


# test on 1 resume
student = resumes.iloc[0]

student_skills = parse_skills(student["standardized_skills"])

results = []

for _, job in jobs.iterrows():

    required_skills = parse_skills(job["standardized_skills"])

    score, common_skills, missing_skills = calculate_match(
        student_skills,
        required_skills
    )

    results.append({
        "job_id": job["job_id"],
        "company_name": job["company_name"],
        "job_title": job["title"],
        "match_score": score,
        "matched_skills": ",".join(common_skills),
        "missing_skills": ",".join(missing_skills)
    })


# sort jobs by matching score
matching_results = pd.DataFrame(results)

matching_results = matching_results.sort_values(by="match_score",ascending=False)

# save matching results
matching_results.to_csv(DATA / "job_matching_results.csv",index=False)

print("Top 10 Job Recommendations:")
print(matching_results.head(10).to_string(index=False))

