from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_RAW = BASE_DIR / "data" / "raw"
DATA_PROCESSED = BASE_DIR / "data" / "processed"

REPORTS_DIR = BASE_DIR / "reports"
RESUME_STORAGE = BASE_DIR / "storage" / "resumes"

LINKEDIN_JOBS = DATA_PROCESSED / "linkedin_jobs_with_skills.csv"
ROLE_RADAR_JOBS = DATA_PROCESSED / "role_radar_jobs_with_skills.csv"