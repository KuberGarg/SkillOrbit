import sys
import ast
import pandas as pd

from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from database.connection import create_connection

DATA = ROOT / "data" / "processed"


def parse_skills(value):

    if isinstance(value, list):
        return {
            str(skill).strip().lower()
            for skill in value
            if str(skill).strip()
        }

    if pd.isna(value):
        return set()

    try:
        result = ast.literal_eval(str(value))

        if isinstance(result, list):
            return {
                str(skill).strip().lower()
                for skill in result
                if str(skill).strip()
            }

    except (ValueError, SyntaxError):
        pass

    return {
        skill.strip().lower()
        for skill in str(value).split(",")
        if skill.strip()
    }


def load_student(student_id):

    conn = create_connection()

    if conn is None:
        raise ConnectionError("Database connection failed.")

    cursor = conn.cursor(dictionary=True)

    try:

        cursor.execute(
            """
            SELECT full_name
            FROM students
            WHERE student_id = %s
            """,
            (student_id,)
        )

        student = cursor.fetchone()

        if not student:
            raise ValueError("Student not found.")

        cursor.execute(
            """
            SELECT skill_name
            FROM student_skills
            WHERE student_id = %s
            AND skill_type = 'Technical'
            """,
            (student_id,)
        )

        skills = cursor.fetchall()

    finally:
        cursor.close()
        conn.close()

    student_skills = {
        row["skill_name"].strip().lower()
        for row in skills
        if row["skill_name"]
    }

    return student["full_name"], student_skills


def run_analysis(student_id):

    print("\nLoading student information...")

    student_name, student_skills = load_student(student_id)

    if not student_skills:
        raise ValueError("No technical skills found for this student.")

    print("Student:", student_name)
    print("Technical skills:", len(student_skills))

    print("\nLoading hybrid recommendations...")

    recommendations = pd.read_csv(
        DATA / "hybrid_job_recommendations.csv"
    )

    if "student_id" not in recommendations.columns:
        raise ValueError(
            "Recommendations file does not contain student_id. "
            "Generate fresh recommendations first."
        )

    recommendations = recommendations[
        recommendations["student_id"] == student_id
    ]

    if recommendations.empty:
        raise ValueError(
            "No recommendations found for this student. "
            "Generate job recommendations first."
        )

    recommendations = recommendations.sort_values(
        "hybrid_score",
        ascending=False
    ).head(1000)

    jobs_data = pd.read_csv(
        DATA / "linkedin_jobs_standardized.csv"
    )

    jobs = recommendations[
        ["job_id", "hybrid_score"]
    ].merge(
        jobs_data[
            ["job_id", "company_name", "title", "standardized_skills"]
        ],
        on="job_id",
        how="left"
    )

    print("Jobs analyzed:", len(jobs))

    print("\nCalculating skill gaps...")

    results = []
    skill_demand = Counter()

    total_required = 0
    total_matched = 0

    for _, job in jobs.iterrows():

        required = parse_skills(job["standardized_skills"])

        if not required:
            continue

        matched = required.intersection(student_skills)
        missing = required.difference(student_skills)

        total_required += len(required)
        total_matched += len(matched)

        skill_demand.update(missing)

        coverage = len(matched) / len(required) * 100

        results.append({
            "student_id": student_id,
            "job_id": job["job_id"],
            "company_name": job["company_name"],
            "job_title": job["title"],
            "hybrid_score": job["hybrid_score"],
            "skill_coverage": round(coverage, 2),
            "matched_skills": ", ".join(sorted(matched)),
            "missing_skills": ", ".join(sorted(missing))
        })

    if not results:
        raise ValueError("No job skill requirements found.")

    gap_results = pd.DataFrame(results)

    gap_results = gap_results.sort_values(
        ["skill_coverage", "hybrid_score"],
        ascending=False
    ).reset_index(drop=True)

    summary = pd.DataFrame(
        skill_demand.items(),
        columns=["missing_skill", "jobs_requiring_skill"]
    )

    if not summary.empty:

        summary = summary.sort_values(
            "jobs_requiring_skill",
            ascending=False
        ).reset_index(drop=True)

        summary["priority"] = summary["jobs_requiring_skill"].apply(
            lambda count: (
                "High" if count >= 50
                else "Medium" if count >= 15
                else "Low"
            )
        )

    coverage = (
        total_matched / total_required * 100
        if total_required else 0
    )

    gap_results.to_csv(
        DATA / "personalized_skill_gap.csv",
        index=False
    )

    summary.to_csv(
        DATA / "skill_gap_summary.csv",
        index=False
    )

    metrics = {
        "student_name": student_name,
        "jobs_analyzed": len(gap_results),
        "total_required": total_required,
        "matched": total_matched,
        "missing": total_required - total_matched,
        "coverage": round(coverage, 2),
        "gap": round(100 - coverage, 2)
    }

    print("\n========== SKILL GAP ANALYSIS ==========")

    print("Student:", student_name)
    print("Jobs analyzed:", len(gap_results))
    print("Overall Skill Coverage:", f"{coverage:.2f}%")
    print("Overall Skill Gap:", f"{100 - coverage:.2f}%")

    print("\nTop 15 Skills to Improve:")

    print(summary.head(15).to_string(index=False))

    print("\nAnalysis completed successfully.")

    return gap_results, summary, metrics


if __name__ == "__main__":

    if len(sys.argv) != 2:

        print(
            "Usage: python src/analysis/skill_gap_analysis.py <student_id>"
        )

        sys.exit(1)

    try:
        run_analysis(int(sys.argv[1]))

    except Exception as error:
        print("\nSkill gap analysis failed:")
        print(error)
        sys.exit(1)
