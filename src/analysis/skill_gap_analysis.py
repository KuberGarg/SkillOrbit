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

    return []

# matching results
jobs=pd.read_csv(DATA/"linkedin_jobs_standardized.csv")
resumes=pd.read_csv(DATA/"resumes_standardized.csv")

# test on 1 resume
student = resumes.iloc[0]
student_skills = set(parse_skills(student["standardized_skills"]))
results = []

for _, job in jobs.iterrows():

    required_skills = set(parse_skills(job["standardized_skills"]))
    matched_skills= student_skills.intersection(required_skills)
    missing_skills= required_skills-student_skills

    coverage=0
    if required_skills:
        coverage=(len(matched_skills)/len(required_skills))*100

        results.append({
                "job_id": job.get("job_id"),
                "company_name": job.get("company_name"),
                "job_title": job.get("title"),
                "skill_coverage": round(coverage,2),
                "matched_skills": sorted(matched_skills),
                "missing_skills": sorted(missing_skills)
            })

#result
gap_results = pd.DataFrame(results)

gap_results = gap_results.sort_values(
    by="skill_coverage",
    ascending=False
)

gap_results.to_csv(DATA/"skill_gap_result.csv",index=False)

print("Student Skills: ")
print(sorted(student_skills))

print("Top 10 skill Gap: ")
print(gap_results.head(10).to_string(index=False))