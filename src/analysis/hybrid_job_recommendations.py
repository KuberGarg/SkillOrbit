import sys
import ast
import argparse
import re
import pandas as pd
import numpy as np

from pathlib import Path
from sentence_transformers import SentenceTransformer

BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE))

from database.connection import create_connection
from features.resume.resume_service import get_latest_resume_text


DATA = BASE / "data" / "processed"

JOB_FILE = DATA / "linkedin_jobs_standardized.csv"
EMBEDDING_FILE = DATA / "job_embeddings.npy"
OUTPUT_FILE = DATA / "hybrid_job_recommendations.csv"

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


def load_student(student_id):

    conn = create_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT *
            FROM students
            WHERE student_id = %s
        """, (student_id,))

        student = cursor.fetchone()

        if not student:
            raise ValueError("Student not found.")

        cursor.execute("""
            SELECT *
            FROM academic_details
            WHERE student_id = %s
            LIMIT 1
        """, (student_id,))

        academic = cursor.fetchone() or {}

        cursor.execute("""
            SELECT skill_name, skill_type
            FROM student_skills
            WHERE student_id = %s
        """, (student_id,))

        skills = cursor.fetchall()

        cursor.execute("""
            SELECT *
            FROM career_preferences
            WHERE student_id = %s
            LIMIT 1
        """, (student_id,))

        preferences = cursor.fetchone() or {}

        cursor.execute("""
            SELECT project_name, description, technologies
            FROM student_projects
            WHERE student_id = %s
        """, (student_id,))

        projects = cursor.fetchall()

        return student, academic, skills, preferences, projects

    finally:
        cursor.close()
        conn.close()


def parse_skills(value):

    if isinstance(value, list):
        return [
            str(x).strip().lower()
            for x in value
            if str(x).strip()
        ]

    if pd.isna(value) or not str(value).strip():
        return []

    value = str(value).strip()

    try:
        parsed = ast.literal_eval(value)

        if isinstance(parsed, list):
            return [
                str(x).strip().lower()
                for x in parsed
                if str(x).strip()
            ]

    except (ValueError, SyntaxError):
        pass

    return [
        x.strip().lower()
        for x in re.split(r"[,;|]", value)
        if x.strip()
    ]


def calculate_skill_score(student_skills, job_skills):

    student_set = set(student_skills)
    job_set = set(job_skills)

    if not job_set:
        return 0, [], []

    matched = sorted(student_set.intersection(job_set))
    missing = sorted(job_set - student_set)

    score = (len(matched) / len(job_set)) * 100

    return round(score, 2), matched, missing


def calculate_education_score(degree, branch, description):

    if not degree and not branch:
        return 70

    text = str(description).lower()

    education_terms = [
        "bachelor", "master", "phd", "doctorate",
        "degree required", "degree in",
        "computer science", "engineering degree"
    ]

    if not any(term in text for term in education_terms):
        return 70

    degree = str(degree or "").lower()
    branch = str(branch or "").lower()

    score = 70

    if any(x in degree for x in ["b.tech", "bachelor", "b.e", "bsc"]):
        if "bachelor" in text or "b.tech" in text:
            score = 100

    if any(x in degree for x in ["master", "m.tech", "m.s", "phd"]):
        if "master" in text or "phd" in text:
            score = 100

    if branch:
        branch_terms = {
            "computer science": [
                "computer science", "computer engineering"
            ],
            "information technology": [
                "information technology", "computer science"
            ],
            "electronics": [
                "electronics", "electrical engineering"
            ],
            "mechanical": ["mechanical engineering"]
        }

        for key, terms in branch_terms.items():
            if key in branch:
                if any(term in text for term in terms):
                    score = max(score, 100)

    return score


def calculate_experience_score(experience_level):

    if pd.isna(experience_level):
        return 70

    level = str(experience_level).lower()

    scores = {
        "internship": 100,
        "entry": 100,
        "associate": 85,
        "mid-senior": 45,
        "director": 20,
        "executive": 10
    }

    for key, score in scores.items():
        if key in level:
            return score

    return 70


def calculate_preference_score(job, preferences):

    scores = []

    title = str(job.get("title", "")).lower()
    description = str(job.get("description", "")).lower()
    location = str(job.get("location", "")).lower()

    role = preferences.get("preferred_role")

    if role:
        role = str(role).lower()

        if role in title:
            scores.append(100)
        elif any(word in title for word in role.split() if len(word) > 2):
            scores.append(60)
        else:
            scores.append(30)

    domain = preferences.get("preferred_domain")

    if domain:
        domain = str(domain).lower()

        if domain in title or domain in description:
            scores.append(100)
        else:
            scores.append(30)

    preferred_location = preferences.get("preferred_location")

    if preferred_location:
        preferred_location = str(preferred_location).lower()

        if preferred_location == "remote":
            scores.append(
                100 if job.get("remote_allowed") == 1 else 40
            )
        elif preferred_location in location:
            scores.append(100)
        else:
            scores.append(40)

    work = preferences.get("work_preference", "Any")

    if work and str(work).lower() != "any":

        remote = job.get("remote_allowed")

        if pd.isna(remote):
            scores.append(70)

        elif str(work).lower() == "remote":
            scores.append(100 if remote == 1 else 30)

        elif str(work).lower() == "on-site":
            scores.append(100 if remote == 0 else 40)

        elif str(work).lower() == "hybrid":
            scores.append(
                100 if "hybrid" in description else 70
            )

    return round(np.mean(scores), 2) if scores else 70


def calculate_personalized_semantic_scores(resume_text, job_embeddings):

    print("\nLoading Sentence Transformer model...")

    model = SentenceTransformer(MODEL_NAME)

    print("Generating personalized resume embedding...")

    resume_embedding = model.encode(
        [resume_text],
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    job_embeddings = np.asarray(job_embeddings, dtype=np.float32)

    if resume_embedding.shape[1] != job_embeddings.shape[1]:
        raise ValueError("Resume and job embedding dimensions do not match.")

    print("Calculating semantic similarity...")

    job_norms = np.linalg.norm(job_embeddings, axis=1, keepdims=True)
    job_norms[job_norms == 0] = 1

    normalized_jobs = job_embeddings / job_norms

    similarities = np.dot(
        normalized_jobs,
        resume_embedding[0]
    )

    min_score = similarities.min()
    max_score = similarities.max()

    if max_score == min_score:
        semantic_scores = np.full(len(similarities), 100.0)
    else:
        semantic_scores = (
            (similarities - min_score)
            / (max_score - min_score)
        ) * 100

    return semantic_scores


def generate_recommendations(student_id):

    print("\nLoading student information...")

    student, academic, skills, preferences, projects = load_student(
        student_id
    )

    student_skills = [
        s["skill_name"].strip().lower()
        for s in skills
        if s["skill_type"] == "Technical"
    ]

    print("Student:", student["full_name"])
    print("Technical skills:", len(student_skills))
    print("Academic projects:", len(projects))

    print("\nRetrieving student's latest resume...")

    resume_text = get_latest_resume_text(student_id)

    if not resume_text:
        raise ValueError(
            "No readable resume found. Please upload a resume first."
        )

    print("Resume retrieved successfully.")

    print("\nLoading job dataset...")

    jobs = pd.read_csv(JOB_FILE)

    print("Total jobs:", len(jobs))

    print("\nLoading job embeddings...")

    job_embeddings = np.load(EMBEDDING_FILE)

    if len(jobs) != len(job_embeddings):
        raise ValueError(
            "Job dataset and embeddings have different row counts."
        )

    semantic_scores = calculate_personalized_semantic_scores(
        resume_text,
        job_embeddings
    )

    jobs["semantic_score"] = semantic_scores

    print("\nCalculating hybrid matching scores...")

    results = []

    degree = academic.get("degree", "")
    branch = academic.get("branch", "")

    for index, job in jobs.iterrows():

        job_skills = parse_skills(job.get("standardized_skills", ""))

        skill_score, matched, missing = calculate_skill_score(
            student_skills,
            job_skills
        )

        semantic_score = float(job["semantic_score"])

        education_score = calculate_education_score(
            degree,
            branch,
            job.get("description", "")
        )

        experience_score = calculate_experience_score(
            job.get("formatted_experience_level")
        )

        preference_score = calculate_preference_score(
            job,
            preferences
        )

        hybrid_score = (
            0.30 * skill_score
            + 0.30 * semantic_score
            + 0.15 * education_score
            + 0.10 * experience_score
            + 0.15 * preference_score
        )

        results.append({
            "student_id": student_id,
            "rank": 0,
            "job_id": job.get("job_id"),
            "company_name": job.get("company_name"),
            "title": job.get("title"),
            "location": job.get("location"),
            "skill_score": round(skill_score, 2),
            "semantic_score": round(semantic_score, 2),
            "education_score": education_score,
            "experience_score": experience_score,
            "preference_score": preference_score,
            "hybrid_score": round(hybrid_score, 2),
            "matched_skills": ", ".join(matched),
            "missing_skills": ", ".join(missing),
            "job_posting_url": job.get("job_posting_url"),
            "application_url": job.get("application_url")
        })

    result_df = pd.DataFrame(results)

    result_df = result_df.sort_values(
        by="hybrid_score",
        ascending=False
    ).reset_index(drop=True)

    result_df["rank"] = range(1, len(result_df) + 1)

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    result_df.to_csv(OUTPUT_FILE, index=False)

    print("\nPersonalized recommendations generated successfully.")
    print("Total recommendations:", len(result_df))
    print("Saved to:", OUTPUT_FILE)

    print("\nTop 10 Recommended Jobs:")

    print(
        result_df[
            [
                "rank",
                "company_name",
                "title",
                "location",
                "hybrid_score"
            ]
        ].head(10).to_string(index=False)
    )

    return result_df


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "student_id",
        type=int,
        help="Student ID"
    )

    args = parser.parse_args()

    try:
        generate_recommendations(args.student_id)

    except Exception as error:
        print("\nRecommendation generation failed:")
        print(error)
        sys.exit(1)
