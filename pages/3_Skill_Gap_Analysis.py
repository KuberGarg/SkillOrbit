import streamlit as st
import pandas as pd
import sys

from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE))

from src.analysis.skill_gap_analysis import run_analysis
from features.student_profile.profile_service import get_student_records


st.set_page_config(
    page_title="Skill Gap Analysis",
    page_icon="📊",
    layout="wide"
)

DATA = BASE / "data" / "processed"

st.title("📊 Personalized Skill Gap Analysis")

st.caption(
    "Identify missing skills and measure your compatibility "
    "with recommended jobs."
)

# Check login
if not st.session_state.get("student"):

    st.warning("Please login through the SkillOrbit home page.")
    st.stop()

student = st.session_state.student
student_id = student["student_id"]

st.success(f"Welcome, {student['full_name']}!")

# Generate analysis
if st.button("Generate Skill Gap Analysis", type="primary"):

    with st.spinner("Analyzing your skills against recommended jobs..."):

        try:
            run_analysis(student_id)

            st.session_state["skill_gap_generated"] = True

            st.success("Skill gap analysis completed!")

        except Exception as e:
            st.error(f"Analysis failed: {e}")

# Display results
if st.session_state.get("skill_gap_generated"):

    gap_file = DATA / "personalized_skill_gap.csv"
    summary_file = DATA / "skill_gap_summary.csv"

    if not gap_file.exists() or not summary_file.exists():
        st.error("Analysis files not found.")
        st.stop()

    gap = pd.read_csv(gap_file)
    summary = pd.read_csv(summary_file)

    records = get_student_records(student_id)

    technical_skills = records["technical"]
    soft_skills = records["soft"]

    # Overview
    st.divider()
    st.header("Skill Overview")

    c1, c2, c3, c4 = st.columns(4)

    average_coverage = gap["skill_coverage"].mean()

    c1.metric(
        "Technical Skills",
        len(technical_skills)
    )

    c2.metric(
        "Missing Skills",
        len(summary)
    )

    c3.metric(
        "Average Job Coverage",
        f"{average_coverage:.2f}%"
    )

    c4.metric(
        "Jobs Analyzed",
        len(gap)
    )

    # Skill coverage chart
    st.divider()
    st.subheader("Skill Coverage")

    chart_data = pd.DataFrame({
        "Category": ["Matched", "Missing"],
        "Skills": [
            len(technical_skills),
            len(summary)
        ]
    })

    st.bar_chart(
        chart_data.set_index("Category")
    )

    # Missing skills
    st.divider()
    st.subheader("Skills You Should Improve")

    if not summary.empty:

        top_skills = summary.head(10).copy()

        st.bar_chart(
            top_skills.set_index("missing_skill")[
                "jobs_requiring_skill"
            ]
        )

        st.dataframe(
            top_skills,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.success("No missing skills found!")

    # Priority distribution
    st.divider()
    st.subheader("Skill Priority Distribution")

    priority_counts = (
        summary["priority"]
        .value_counts()
        .reindex(["High", "Medium", "Low"], fill_value=0)
    )

    st.bar_chart(priority_counts)

    # Job-wise analysis
    st.divider()
    st.subheader("Job-wise Skill Gap")

    st.dataframe(
        gap[
            [
                "company_name",
                "job_title",
                "hybrid_score",
                "skill_coverage",
                "matched_skills",
                "missing_skills"
            ]
        ],
        use_container_width=True,
        hide_index=True
    )

    # Download reports
    st.divider()
    st.subheader("Download Reports")

    c1, c2 = st.columns(2)

    c1.download_button(
        "Download Skill Gap Report",
        gap.to_csv(index=False),
        "personalized_skill_gap.csv",
        "text/csv"
    )

    c2.download_button(
        "Download Missing Skills Summary",
        summary.to_csv(index=False),
        "skill_gap_summary.csv",
        "text/csv"
    )

else:

    st.info(
        "Click Generate Skill Gap Analysis to view your personalized report."
    )

st.caption("SkillOrbit | Personalized Career Intelligence")
