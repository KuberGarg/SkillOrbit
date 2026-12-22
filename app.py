import streamlit as st

from features.student_profile.profile import (
    show_auth_page,
    show_resume_profile
)

st.set_page_config(
    page_title="SkillOrbit",
    page_icon="🎓",
    layout="wide"
)

if not st.session_state.get("student"):
    show_auth_page()

else:

    student = st.session_state.student

    def dashboard():
        st.title("🏠 Dashboard")
        st.header(f"Welcome, {student['full_name']}!")
        st.info("Your personalized career dashboard is coming together.")

    def explore_jobs():
        st.title("💼 Explore Jobs")
        st.info("Job Market Intelligence and AI Job Matching will appear here.")

    def resume_profile():
        show_resume_profile()

    def career_analysis():
        st.title("📊 Career Analysis")
        st.info("Hybrid Job Matching and Skill Gap Analysis will appear here.")

    def skill_development():
        st.title("🚀 Skill Development")
        st.info("Your personalized skill recommendations will appear here.")

    pages = [
        st.Page(dashboard, title="Dashboard", icon="🏠", default=True),
        st.Page(explore_jobs, title="Explore Jobs", icon="💼"),
        st.Page(resume_profile, title="Resume & Profile", icon="📄"),
        st.Page(career_analysis, title="Career Analysis", icon="📊"),
        st.Page(skill_development, title="Skill Development", icon="🚀")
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