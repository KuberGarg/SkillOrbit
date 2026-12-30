import streamlit as st
import pandas as pd
from pathlib import Path

from features.student_profile.profile import (
    show_auth_page,
    show_resume_profile
)


st.set_page_config(
    page_title="SkillOrbit",
    page_icon="🎓",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parent


# ---------------- DASHBOARD ----------------

def dashboard(student):

    student_id = student["student_id"]

    st.title("🎓 Dashboard")

    st.header(f"Welcome, {student['full_name']}!")

    st.write(
        "Your personalized overview of jobs, career readiness "
        "and skill development."
    )

    st.divider()

    # Student information

    st.subheader("Your Profile")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Student ID",
        student_id
    )

    col2.metric(
        "Name",
        student.get("full_name", "Student")
    )

    col3.metric(
        "Location",
        student.get("city") or "Not provided"
    )

    st.divider()

    # Job recommendation information

    st.subheader("💼 Job Matching Overview")

    recommendations = st.session_state.get(
        f"job_recommendations_{student_id}"
    )

    if recommendations is None:

        recommendations_file = (
            BASE_DIR / "data" / "processed"
            / "hybrid_job_recommendations.csv"
        )

        if recommendations_file.exists():

            try:

                saved = pd.read_csv(recommendations_file)

                if "student_id" in saved.columns:

                    recommendations = saved[
                        saved["student_id"] == student_id
                    ].copy()

            except Exception:
                recommendations = None

    if recommendations is not None and not recommendations.empty:

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Recommended Jobs",
            f"{len(recommendations):,}"
        )

        col2.metric(
            "Average Match",
            f"{recommendations['hybrid_score'].mean():.2f}%"
        )

        col3.metric(
            "Best Match",
            f"{recommendations['hybrid_score'].max():.2f}%"
        )

        st.caption(
            "Your recommendations are generated using your resume, "
            "skills, education and career preferences."
        )

    else:

        st.info(
            "You haven't generated job recommendations yet. "
            "Visit Explore Jobs to find suitable opportunities."
        )

    st.divider()

    # Career readiness

    st.subheader("📊 Career Readiness")

    analysis = st.session_state.get(
        f"career_analysis_{student_id}"
    )

    if analysis is not None:

        metrics = analysis["metrics"]

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Skill Coverage",
            f"{metrics['coverage']:.2f}%"
        )

        col2.metric(
            "Skill Gap",
            f"{metrics['gap']:.2f}%"
        )

        col3.metric(
            "Jobs Analyzed",
            f"{metrics['jobs_analyzed']:,}"
        )

        st.progress(
            max(0.0, min(1.0, metrics["coverage"] / 100))
        )

        st.caption(
            "Your skill coverage indicates how well your current "
            "skills match the requirements of analyzed jobs."
        )

    else:

        st.info(
            "Your career readiness report is not available yet. "
            "Visit Career Analysis to run your skill gap analysis."
        )

    st.divider()

    # Learning roadmap

    st.subheader("🚀 Skill Development Overview")

    if analysis is not None:

        gaps = analysis["summary"]

        if gaps.empty:

            st.success(
                "No skill gaps were identified in the analyzed jobs."
            )

        else:

            col1, col2 = st.columns(2)

            col1.metric(
                "Skills to Improve",
                len(gaps)
            )

            col2.metric(
                "High Priority Skills",
                int((gaps["priority"] == "High").sum())
            )

            st.write("Your top skills to improve:")

            for _, row in gaps.head(5).iterrows():

                st.write(
                    f"• **{row['missing_skill'].title()}** "
                    f"— {row['priority']} Priority"
                )

            st.caption(
                "Visit Skill Development to view your complete "
                "personalized learning roadmap."
            )

    else:

        st.info(
            "Run Career Analysis first to unlock your personalized "
            "skill development recommendations."
        )

    st.divider()

    # Navigation shortcuts

    st.subheader("⚡ Quick Navigation")

    col1, col2 = st.columns(2)

    with col1:

        st.page_link(
            PAGES[1],
            label="Explore Jobs",
            icon="💼",
            use_container_width=True
        )

        st.page_link(
            PAGES[2],
            label="Resume & Profile",
            icon="📄",
            use_container_width=True
        )

    with col2:

        st.page_link(
            PAGES[3],
            label="Career Analysis",
            icon="📊",
            use_container_width=True
        )

        st.page_link(
            PAGES[4],
            label="Skill Development",
            icon="🚀",
            use_container_width=True
        )


# ---------------- EXPLORE JOBS ----------------

def explore_jobs(student):

    st.title("💼 Explore Jobs")

    st.write(
        "Discover jobs matched to your resume, skills and career preferences."
    )

    student_id = student["student_id"]

    if st.button(
        "Generate My Job Recommendations",
        type="primary"
    ):

        try:

            from src.analysis.hybrid_job_recommendations import (
                generate_recommendations
            )

            with st.spinner(
                "Analyzing your resume and matching available jobs..."
            ):

                recommendations = generate_recommendations(student_id)

                st.session_state[
                    f"job_recommendations_{student_id}"
                ] = recommendations

        except Exception as error:

            st.error(f"Unable to generate recommendations: {error}")
            return

    recommendations = st.session_state.get(
        f"job_recommendations_{student_id}"
    )

    if recommendations is None:

        st.info(
            "Click the button above to generate your personalized job recommendations."
        )

        return

    if recommendations.empty:

        st.warning("No job recommendations found.")
        return

    st.success(
        f"{len(recommendations):,} jobs matched to your profile."
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Jobs", f"{len(recommendations):,}")

    col2.metric(
        "Average Match Score",
        f"{recommendations['hybrid_score'].mean():.2f}%"
    )

    col3.metric(
        "Top Match Score",
        f"{recommendations['hybrid_score'].max():.2f}%"
    )

    st.divider()

    st.subheader("Filter Jobs")

    col1, col2 = st.columns(2)

    with col1:

        search_role = st.text_input("Search Job Title")

    with col2:

        locations = sorted(
            recommendations["location"]
            .dropna()
            .astype(str)
            .unique()
        )

        selected_location = st.selectbox(
            "Location",
            ["All Locations"] + locations
        )

    filtered = recommendations.copy()

    if search_role:

        filtered = filtered[
            filtered["title"].str.contains(
                search_role,
                case=False,
                na=False
            )
        ]

    if selected_location != "All Locations":

        filtered = filtered[
            filtered["location"] == selected_location
        ]

    st.subheader("Recommended Jobs")

    st.caption(f"Showing {len(filtered):,} matching jobs")

    st.dataframe(
        filtered.head(100),
        use_container_width=True,
        hide_index=True,
        column_config={

            "job_posting_url": st.column_config.LinkColumn(
                "Job Details",
                display_text="View Job"
            ),

            "application_url": st.column_config.LinkColumn(
                "Apply",
                display_text="Apply Now"
            ),

            "hybrid_score": st.column_config.ProgressColumn(
                "Match Score",
                min_value=0,
                max_value=100,
                format="%.2f%%"
            )
        }
    )

    st.download_button(
        "Download Job Recommendations",
        data=filtered.to_csv(index=False).encode("utf-8"),
        file_name="my_job_recommendations.csv",
        mime="text/csv"
    )


# ---------------- RESUME & PROFILE ----------------

def resume_profile():

    show_resume_profile()


# ---------------- CAREER ANALYSIS ----------------

def career_analysis():

    st.title("📊 Career Analysis")

    st.write(
        "Understand your job-market readiness and identify "
        "the skills you need to improve."
    )

    student_id = st.session_state.student["student_id"]

    if st.button("Run My Career Analysis", type="primary"):

        try:

            from src.analysis.skill_gap_analysis import run_analysis

            with st.spinner(
                "Analyzing your skills against recommended jobs..."
            ):

                gap_results, summary, metrics = run_analysis(student_id)

                st.session_state[
                    f"career_analysis_{student_id}"
                ] = {
                    "gap_results": gap_results,
                    "summary": summary,
                    "metrics": metrics
                }

        except Exception as error:

            st.error(f"Career analysis failed: {error}")
            return

    analysis = st.session_state.get(
        f"career_analysis_{student_id}"
    )

    if analysis is None:

        st.info(
            "Click 'Run My Career Analysis' to analyze your skills "
            "against your personalized job recommendations."
        )

        return

    metrics = analysis["metrics"]
    summary = analysis["summary"]
    gap_results = analysis["gap_results"]

    st.divider()

    st.subheader("Your Career Readiness")

    col1, col2, col3 = st.columns(3)

    col1.metric("Skill Coverage", f"{metrics['coverage']:.2f}%")
    col2.metric("Skill Gap", f"{metrics['gap']:.2f}%")
    col3.metric("Jobs Analyzed", f"{metrics['jobs_analyzed']:,}")

    st.progress(
        max(0.0, min(1.0, metrics["coverage"] / 100))
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Required Skills", f"{metrics['total_required']:,}")
    col2.metric("Matched Skills", f"{metrics['matched']:,}")
    col3.metric("Missing Skills", f"{metrics['missing']:,}")

    st.divider()

    st.subheader("Skills You Should Improve")

    if summary.empty:

        st.success(
            "Excellent! No missing skills were identified "
            "in the analyzed jobs."
        )

    else:

        st.dataframe(
            summary,
            use_container_width=True,
            hide_index=True
        )

        st.subheader("Most Demanded Missing Skills")

        chart_data = (
            summary.head(10)
            .set_index("missing_skill")["jobs_requiring_skill"]
        )

        st.bar_chart(chart_data)

        st.subheader("Priority Breakdown")

        priority_counts = (
            summary.groupby("priority")["missing_skill"]
            .count()
            .reindex(["High", "Medium", "Low"], fill_value=0)
        )

        col1, col2, col3 = st.columns(3)

        col1.metric("High Priority", int(priority_counts["High"]))
        col2.metric("Medium Priority", int(priority_counts["Medium"]))
        col3.metric("Low Priority", int(priority_counts["Low"]))

    st.divider()

    st.subheader("Job-wise Skill Analysis")

    st.caption(
        "See how your current skills match individual job requirements."
    )

    if not gap_results.empty:

        display_results = gap_results.copy()

        display_results["missing_skills"] = (
            display_results["missing_skills"].fillna("")
        )

        st.dataframe(
            display_results[
                [
                    "company_name",
                    "job_title",
                    "hybrid_score",
                    "skill_coverage",
                    "matched_skills",
                    "missing_skills"
                ]
            ].head(100),
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "Download Career Analysis",
            data=gap_results.to_csv(index=False).encode("utf-8"),
            file_name="my_career_analysis.csv",
            mime="text/csv"
        )


# ---------------- SKILL DEVELOPMENT ----------------

def skill_development():

    st.title("🚀 Skill Development")

    st.write(
        "Follow a personalized learning roadmap to improve your "
        "skills and become more competitive in the job market."
    )

    student_id = st.session_state.student["student_id"]

    analysis = st.session_state.get(
        f"career_analysis_{student_id}"
    )

    if analysis is None:

        st.warning(
            "Please run Career Analysis first to generate "
            "your personalized learning roadmap."
        )

        return

    gaps = analysis["summary"]

    if gaps.empty:

        st.success(
            "Congratulations! No skill gaps were identified "
            "in your analyzed jobs."
        )

        return

    try:

        from src.analysis.skill_recommendations import (
            generate_recommendations
        )

        with st.spinner(
            "Preparing your personalized learning roadmap..."
        ):

            recommendations = generate_recommendations(gaps)

    except Exception as error:

        st.error(
            f"Unable to generate learning recommendations: {error}"
        )

        return

    if recommendations.empty:

        st.info("No learning recommendations available.")
        return

    st.success(
        f"{len(recommendations)} learning recommendations generated."
    )

    st.divider()

    st.subheader("Your Learning Overview")

    col1, col2, col3 = st.columns(3)

    col1.metric("Skills to Improve", len(recommendations))

    col2.metric(
        "High Priority",
        int((recommendations["priority"] == "High").sum())
    )

    col3.metric(
        "Medium Priority",
        int((recommendations["priority"] == "Medium").sum())
    )

    st.divider()

    st.subheader("Personalized Learning Roadmap")

    priority_icons = {
        "High": "🔴",
        "Medium": "🟡",
        "Low": "🟢"
    }

    for _, row in recommendations.iterrows():

        priority = row["priority"]
        icon = priority_icons.get(priority, "⚪")

        with st.expander(
            f"{icon} {row['recommendation_rank']}. "
            f"{row['skill'].title()} — {priority} Priority",
            expanded=(row["recommendation_rank"] == 1)
        ):

            col1, col2 = st.columns(2)

            with col1:

                st.markdown("**Learning Focus**")
                st.write(row["learning_focus"])

                st.markdown("**Estimated Duration**")
                st.info(row["estimated_learning_time"])

            with col2:

                st.markdown("**Recommended Project**")
                st.write(row["recommended_project"])

                st.markdown("**Job Market Demand**")

                st.metric(
                    "Jobs requiring this skill",
                    int(row["jobs_requiring_skill"])
                )

    st.divider()

    st.subheader("Download Your Learning Roadmap")

    st.download_button(
        "Download Learning Roadmap",
        data=recommendations.to_csv(index=False).encode("utf-8"),
        file_name="my_learning_roadmap.csv",
        mime="text/csv"
    )


# ---------------- PAGE NAVIGATION ----------------

def dashboard_page():

    dashboard(st.session_state.student)


def explore_jobs_page():

    explore_jobs(st.session_state.student)


PAGES = [

    st.Page(
        dashboard_page,
        title="Dashboard",
        url_path="dashboard",
        icon="🎓",
        default=True
    ),

    st.Page(
        explore_jobs_page,
        title="Explore Jobs",
        url_path="explore-jobs",
        icon="💼"
    ),

    st.Page(
        resume_profile,
        title="Resume & Profile",
        url_path="resume-profile",
        icon="📄"
    ),

    st.Page(
        career_analysis,
        title="Career Analysis",
        url_path="career-analysis",
        icon="📊"
    ),

    st.Page(
        skill_development,
        title="Skill Development",
        url_path="skill-development",
        icon="🚀"
    )
]


# ---------------- MAIN ----------------

def main():

    if not st.session_state.get("student"):

        show_auth_page()

    else:

        student = st.session_state.student

        with st.sidebar:

            st.title("🎓 SkillOrbit")

            st.caption(
                f"Welcome, {student['full_name']}"
            )

            if st.button("Logout", use_container_width=True):

                st.session_state.student = None
                st.session_state.resume_data = None

                st.rerun()

        navigation = st.navigation(PAGES)

        navigation.run()


if __name__ == "__main__":

    main()
