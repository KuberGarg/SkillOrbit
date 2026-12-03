
import pandas as pd
import re
from pathlib import Path

# Linkdine dataset cleaning
RAW = Path("data/raw")
PROCESSED = Path("data/processed")
PROCESSED.mkdir(parents=True, exist_ok=True)


# clean text
def clean_text(value):
    if pd.isna(value):
        return ""
    return re.sub(r"\s+", " ", str(value)).strip()


# Save data into csv
def save_data(df, filename):
    df.to_csv(PROCESSED / filename, index=False, encoding="utf-8-sig")
    print(filename, "Saved | Total Records:", len(df))


# Read JSON dataset
def read_json(path):
    if not path.exists() or path.stat().st_size == 0:
        return pd.DataFrame()
    try:
        return pd.read_json(path, lines=True)
    except ValueError:
        try:
            return pd.read_json(path)
        except ValueError:
            return pd.DataFrame()


# Clean Linkedin job dataset
jobs = pd.read_csv(
    RAW / "linkedin_jobs" / "postings.csv",
    low_memory=False
)

jobs = jobs[[
    "job_id", "company_name", "title", "description", "location",
    "formatted_work_type", "formatted_experience_level",
    "remote_allowed", "normalized_salary", "currency",
    "company_id", "job_posting_url", "application_url"
]].copy()

jobs.dropna(subset=["job_id", "title", "description"], inplace=True)
jobs.drop_duplicates(subset=["job_id"], inplace=True)

for col in ["company_name", "title", "description", "location"]:
    jobs[col] = jobs[col].apply(clean_text)

jobs["title"] = jobs["title"].str.lower()
jobs["description"] = jobs["description"].str.lower()


# job skills and skills dataset in linkedin
job_skills = pd.read_csv(
    RAW / "linkedin_jobs" / "jobs" / "job_skills.csv"
)

skills = pd.read_csv(
    RAW / "linkedin_jobs" / "mappings" / "skills.csv"
)

# merge both file
job_skills = job_skills.merge(
    skills,
    on="skill_abr",
    how="left"
)

job_skills = (
    job_skills.groupby("job_id")["skill_name"]
    .apply(lambda x: ",".join(sorted(set(x.dropna().astype(str)))))
    .reset_index(name="required_skills")
)

# merge it with job posting
jobs = jobs.merge(job_skills, on="job_id", how="left")
jobs["required_skills"] = jobs["required_skills"].fillna("")

save_data(jobs, "linkedin_jobs_cleaned.csv")


# clean Role radar dataset
role_jobs = read_json(RAW / "role_radar" / "scraped_jobs.json")

if not role_jobs.empty:
    role_jobs.rename(columns={
        "id": "job_id",
        "company": "company_name",
        "seniority_level": "experience_level",
        "employment_type": "work_type",
        "url": "job_url"
    }, inplace=True)

    role_jobs.dropna(subset=["job_id", "title", "description"], inplace=True)
    role_jobs.drop_duplicates(subset=["job_id"], inplace=True)

    for col in ["company_name", "title", "description", "location"]:
        if col in role_jobs.columns:
            role_jobs[col] = role_jobs[col].apply(clean_text)

    role_jobs["title"] = role_jobs["title"].str.lower()
    role_jobs["description"] = role_jobs["description"].str.lower()
    role_jobs["source"] = "Role Radar"

    save_data(role_jobs, "role_radar_jobs_cleaned.csv")


# role radar synthetic profile data
profiles = read_json(RAW / "role_radar" / "synthetic_profiles.json")

if not profiles.empty:

    profiles["skills"] = profiles.apply(
        lambda r: ",".join(
            (r.get("skills_primary", []) if isinstance(r.get("skills_primary"), list) else []) +
            (r.get("skills_secondary", []) if isinstance(r.get("skills_secondary"), list) else [])
        ), axis=1
    )

    profiles["preferred_domains"] = profiles["domains"].apply(
        lambda x: ",".join(map(str, x)) if isinstance(x, list) else ""
    )

    profiles["preferred_locations"] = profiles["preferences"].apply(
        lambda x: ",".join(x.get("locations", [])) if isinstance(x, dict) else ""
    )

    if "preferred_role" not in profiles.columns:
        for col in ["role", "desired_role", "target_role"]:
            if col in profiles.columns:
                profiles.rename(columns={col: "preferred_role"}, inplace=True)
                break

    student_columns = [
        "profile_id", "preferred_role", "skills", "experience_years",
        "seniority", "preferred_domains", "preferred_locations", "career_intent"
    ]

    for col in student_columns:
        if col not in profiles.columns:
            profiles[col] = ""

    save_data(profiles[student_columns].copy(), "student_profiles_clean.csv")


# Resume dataset cleaning
resume_files = list((RAW / "resumes").glob("*.csv"))

if resume_files:
    resumes = pd.read_csv(
        resume_files[0],
        encoding="latin1",
        low_memory=False
    )

    resumes.columns = resumes.columns.str.strip()

    resumes.dropna(subset=["Category", "Resume"], inplace=True)
    resumes.drop_duplicates(subset=["Resume"], inplace=True)

    resumes["Resume"] = resumes["Resume"].apply(clean_text).str.lower()
    resumes["Category"] = resumes["Category"].apply(clean_text)

    save_data(resumes, "resumes_clean.csv")
else:
    print("Resume dataset not found")


# Resume job fit dataset cleaning
fit_file = RAW / "resume_job_fit" / "job_resume_fit.csv"

if fit_file.exists():
    fit = pd.read_csv(fit_file, encoding="latin1", low_memory=False)

    fit.dropna(subset=["resume_text", "job_text"], inplace=True)
    fit.drop_duplicates(subset=["ID"], inplace=True)

    fit["resume_text"] = fit["resume_text"].apply(clean_text)
    fit["job_text"] = fit["job_text"].apply(clean_text)

    save_data(fit, "resume_job_fit_clean.csv")


# master skills
skill_master = skills[["skill_abr", "skill_name"]].copy()

skill_master["skill_name"] = skill_master["skill_name"].apply(clean_text)
skill_master.drop_duplicates(subset=["skill_abr"], inplace=True)

save_data(skill_master, "skill_master.csv")
