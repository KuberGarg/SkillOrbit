import streamlit as st
import pandas as pd
from pathlib import Path
import sys

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE))

from src.analysis.skill_recommendations import generate_recommendations

DATA = BASE / "data" / "processed"

st.set_page_config(
    page_title="Skill Recommendations",
    page_icon="🎯",
    layout="wide"
)

st.title("🎯 Personalized Skill Recommendations")

st.caption(
    "Discover which skills you should learn to improve your job opportunities."
)

# Login verification
if not st.session_state.get("student"):
    st.warning("Please login through the SkillOrbit home page.")
    st.stop()

student = st.session_state.student

st.success(f"Welcome, {student['full_name']}!")

# Generate recommendations
if st.button("Generate Recommendations", type="primary"):

    try:
        with st.spinner("Generating your learning recommendations..."):
            generate_recommendations()

        st.session_state["recommendations_generated"] = True
        st.session_state["recommendations_student_id"] = student["student_id"]

        st.success("Recommendations generated successfully!")

    except Exception as e:
        st.error(f"Error generating recommendations: {e}")

# Display recommendations
if (
    st.session_state.get("recommendations_generated")
    and st.session_state.get("recommendations_student_id") == student["student_id"]
):

    file_path = DATA / "personalized_skill_recommendations.csv"

    if not file_path.exists():
        st.error("Recommendation file not found.")
        st.stop()

    df = pd.read_csv(file_path)

    if df.empty:
        st.success("No missing skills found. Your profile matches all analyzed skill requirements!")
        st.stop()

    # Overview
    st.divider()
    st.subheader("Learning Overview")

    high = (df["priority"] == "High").sum()
    medium = (df["priority"] == "Medium").sum()
    low = (df["priority"] == "Low").sum()

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Skills", len(df))
    c2.metric("High Priority", high)
    c3.metric("Medium Priority", medium)
    c4.metric("Low Priority", low)

    # Priority chart
    st.divider()
    st.subheader("Skill Priority Distribution")

    priority_data = pd.Series({
        "High": high,
        "Medium": medium,
        "Low": low
    })

    st.bar_chart(priority_data)

    # Filter
    st.divider()
    st.subheader("Your Learning Roadmap")

    selected_priority = st.selectbox(
        "Filter by priority",
        ["All", "High", "Medium", "Low"]
    )

    if selected_priority == "All":
        filtered = df.copy()
    else:
        filtered = df[df["priority"] == selected_priority]

    st.dataframe(
        filtered,
        use_container_width=True,
        hide_index=True
    )

    # Detailed recommendations
    st.divider()
    st.subheader("Recommended Learning Paths")

    for _, row in filtered.iterrows():

        with st.expander(
            f"{row['recommendation_rank']}. {row['skill'].title()} — {row['priority']} Priority"
        ):

            st.write(
                f"**Required by:** {row['jobs_requiring_skill']} jobs"
            )

            st.write("**What to learn:**")
            st.write(row["learning_focus"])

            st.write("**Recommended project:**")
            st.write(row["recommended_project"])

            st.write("**Estimated learning time:**")
            st.write(row["estimated_learning_time"])

    # Download
    st.divider()
    st.subheader("Download Your Learning Plan")

    st.download_button(
        "Download Skill Recommendations",
        df.to_csv(index=False),
        "personalized_skill_recommendations.csv",
        "text/csv"
    )

else:
    st.info("Click Generate Recommendations to view your learning roadmap.")

st.caption("SkillOrbit | AI-Powered Career Guidance")