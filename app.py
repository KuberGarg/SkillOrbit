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

    st.title("🏠 Dashboard")
    st.header(f"Welcome, {student['full_name']}!")

    st.info("Your personalized career dashboard is coming together.")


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

    col1.metric(
        "Total Jobs",
        f"{len(recommendations):,}"
    )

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

        search_role = st.text_input(
            "Search Job Title"
        )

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

    st.caption(
        f"Showing {len(filtered):,} matching jobs"
    )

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

    st.info(
        "Hybrid Job Matching and Skill Gap Analysis will appear here."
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
                icon="🏠",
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

            st.caption(
                f"Welcome, {student['full_name']}"
            )

            if st.button(
                "Logout",
                use_container_width=True
            ):

                st.session_state.student = None
                st.session_state.resume_data = None

                st.rerun()

        navigation = st.navigation(pages)

        navigation.run()


if __name__ == "__main__":

    main()
