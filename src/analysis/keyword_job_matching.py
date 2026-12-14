import pandas as pd
import ast
from pathlib import Path

BASE = Path(__file__).resolve().parents[2]
DATA = BASE / "data" / "processed"

TECHNICAL_SKILLS = {
    "python", "java", "sql", "mysql", "machine learning",
    "deep learning", "data science", "data analysis",
    "pandas", "numpy", "scikit-learn", "tensorflow",
    "pytorch", "excel", "power bi", "tableau",
    "aws", "azure", "javascript", "react", "html",
    "css", "c++", "git", "linux", "docker",
    "kubernetes", "nlp", "statistics", "spark",
    "mongodb", "postgresql", "flask", "django"
}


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


def run_keyword_matching(resume_index=0):

    resumes = pd.read_csv(DATA / "resumes_standardized.csv")
    jobs = pd.read_csv(DATA / "linkedin_jobs_standardized.csv")

    if resume_index < 0 or resume_index >= len(resumes):
        raise IndexError("Invalid resume index")

    resume_skills = {
        skill.lower()
        for skill in parse_skills(
            resumes.iloc[resume_index]["standardized_skills"]
        )
    }

    resume_technical = resume_skills.intersection(TECHNICAL_SKILLS)

    results = []

    for _, job in jobs.iterrows():

        job_skills = {
            skill.lower()
            for skill in parse_skills(job["standardized_skills"])
        }

        job_technical = job_skills.intersection(TECHNICAL_SKILLS)

        if not job_technical:
            continue

        matched = resume_technical.intersection(job_technical)
        missing = job_technical.difference(resume_technical)

        score = len(matched) / len(job_technical) * 100

        results.append({
            "job_id": job["job_id"],
            "company_name": job["company_name"],
            "title": job["title"],
            "location": job["location"],
            "matched_skills": sorted(matched),
            "missing_skills": sorted(missing),
            "keyword_score": round(score, 2),
            "job_posting_url": job["job_posting_url"],
            "application_url": job["application_url"]
        })

    results = pd.DataFrame(results)

    return results.sort_values(
        "keyword_score",
        ascending=False
    ).reset_index(drop=True)


if __name__ == "__main__":

    results = run_keyword_matching(resume_index=0)

    results.to_csv(
        DATA / "keyword_job_matching_results.csv",
        index=False
    )

    print("\nResume Technical Skills:")
    print(sorted(resume_technical) if False else "See resume skill list above")

    print("\nTop 10 Keyword-Based Job Recommendations:")
    print(results.head(10).to_string(index=False))

    print("\nTotal recommendations:", len(results))