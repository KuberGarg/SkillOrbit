import streamlit as st
import pandas as pd
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE))

from src.analysis.tfidf_job_matching import run_matching

st.set_page_config(
    page_title="Job Matching",
    page_icon="🎯",
    layout="wide"
)

DATA = BASE / "data/processed/resumes_standardized.csv"

st.title("🎯 AI Job Recommendations")
st.caption("Find jobs matching your resume using TF-IDF similarity.")


@st.cache_data
def load_resumes():
    return pd.read_csv(DATA)


resumes = load_resumes()

# Resume selection
st.subheader("Select Resume")

resume_index = st.selectbox(
    "Choose a resume",
    range(len(resumes)),
    format_func=lambda i: f"Resume {i + 1} - {resumes.iloc[i]['Category']}"
)

if st.button("Generate Recommendations", type="primary"):

    with st.spinner("Analyzing resume and matching jobs..."):
        results = run_matching(resume_index)

    st.session_state["matching_results"] = results
    st.session_state["selected_resume"] = resume_index


if "matching_results" in st.session_state:

    df = st.session_state["matching_results"]

    st.success("Job recommendations generated successfully!")

    # Filters
    st.sidebar.header("Job Filters")

    roles = sorted(df["title"].dropna().unique())
    locations = sorted(df["location"].dropna().unique())

    selected_roles = st.sidebar.multiselect("Job Roles", roles)
    selected_locations = st.sidebar.multiselect("Locations", locations)

    min_score = st.sidebar.slider(
        "Minimum Match Score (%)", 0, 100, 0
    )

    filtered = df.copy()

    if selected_roles:
        filtered = filtered[filtered["title"].isin(selected_roles)]

    if selected_locations:
        filtered = filtered[filtered["location"].isin(selected_locations)]

    filtered = filtered[filtered["tfidf_score"] >= min_score]

    filtered = filtered.sort_values(
        "tfidf_score", ascending=False
    )

    # Overview
    st.subheader("Matching Overview")

    c1, c2, c3 = st.columns(3)

    c1.metric("Available Jobs", len(filtered))

    c2.metric(
        "Highest Match",
        f"{filtered['tfidf_score'].max():.2f}%"
        if not filtered.empty else "0%"
    )

    c3.metric(
        "Average Match",
        f"{filtered['tfidf_score'].mean():.2f}%"
        if not filtered.empty else "0%"
    )

    st.divider()
    st.header("🏆 Recommended Jobs")

    if filtered.empty:
        st.warning("No jobs found. Try changing your filters.")

    else:
        display = filtered.copy()

        display["Apply / View Job"] = (
            display["application_url"].fillna("")
            .replace("", pd.NA)
            .fillna(display["job_posting_url"])
        )

        display = display.rename(columns={
            "title": "Job Title",
            "company_name": "Company",
            "location": "Location",
            "tfidf_score": "Match Score (%)"
        })

        st.dataframe(
            display[
                [
                    "Job Title",
                    "Company",
                    "Location",
                    "Match Score (%)",
                    "Apply / View Job"
                ]
            ],
            use_container_width=True,
            hide_index=True,
            column_config={
                "Apply / View Job": st.column_config.LinkColumn(
                    "Apply / View Job",
                    display_text="Open Job"
                )
            }
        )

        st.download_button(
            "Download Recommendations",
            filtered.to_csv(index=False),
            "job_recommendations.csv",
            "text/csv"
        )

else:
    st.info("Select a resume and click Generate Recommendations.")

st.caption("SkillOrbit | AI-Powered Job Matching")
