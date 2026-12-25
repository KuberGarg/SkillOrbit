import streamlit as st
import pandas as pd

from features.student_profile.profile import (
    show_auth_page,
    show_resume_profile
)


st.set_page_config(
    page_title="SkillOrbit",
    page_icon="🎓",
    layout="wide"
)


def dashboard(student):

    st.title("🎓 Dashboard")
    st.header(f"Welcome, {student['full_name']}!")

    st.info("Your personalized career dashboard is coming together.")


def explore_jobs(student):

    st.title("💼 Explore Jobs")

    st.write(
        "Discover jobs matched to your resume, skills and career preferences."
    )

    student_id = student["student_id"]

    if st.button("Generate My Job Recommendations", type="primary"):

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


def resume_profile():

    show_resume_profile()


def career_analysis():

    st.title("📊 Career Analysis")

    st.write(
        "Understand your job-market readiness and identify the skills "
        "you need to improve."
    )

    student_id = st.session_state.student["student_id"]

    if st.button("Run My Career Analysis", type="primary"):

        try:

            from src.analysis.skill_gap_analysis import run_analysis

            with st.spinner("Analyzing your skills against recommended jobs..."):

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

    col1, col2, col3 = st.columns(3)

    col1.metric("Required Skills", f"{metrics['total_required']:,}")

    col2.metric("Matched Skills", f"{metrics['matched']:,}")

    col3.metric("Missing Skills", f"{metrics['missing']:,}")

    st.divider()

    st.subheader("Skills You Should Improve")

    if summary.empty:

        st.success(
            "Excellent! No missing skills were identified in the analyzed jobs."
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
        "See how your current skills match the requirements of individual jobs."
    )

    if not gap_results.empty:

        display_results = gap_results.copy()

        display_results["missing_skills"] = (
            display_results["missing_skills"]
            .fillna("")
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


def skill_development():

    st.title("🚀 Skill Development")

    st.info(
        "Your personalized skill recommendations will appear here."
    )


def dashboard_page():

    dashboard(st.session_state.student)


def explore_jobs_page():

    explore_jobs(st.session_state.student)


def main():

    if not st.session_state.get("student"):

        show_auth_page()

    else:

        student = st.session_state.student

        pages = [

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

        with st.sidebar:

            st.title("🎓 SkillOrbit")

            st.caption(f"Welcome, {student['full_name']}")

            if st.button("Logout", use_container_width=True):

                st.session_state.student = None
                st.session_state.resume_data = None

                st.rerun()

        navigation = st.navigation(pages)

        navigation.run()


if __name__ == "__main__":

    main()