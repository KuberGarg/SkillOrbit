import streamlit as st
import pandas as pd
from pathlib import Path

st.set_page_config(
    page_title="Job Matching",
    page_icon="🎯",
    layout="wide"
)

DATA = (
    Path(__file__).resolve().parents[1]
    / "data/processed/tfidf_job_matching_results.csv"
)


@st.cache_data
def load_data():
    return pd.read_csv(DATA)


st.title("🎯 AI Job Recommendations")
st.caption("Find jobs matching your resume using TF-IDF similarity.")

if not DATA.exists():
    st.error("Matching results not found. Run the TF-IDF matching program first.")
    st.stop()

df = load_data()

# Clean data
df["company_name"] = df["company_name"].fillna("Not Available")
df["location"] = df["location"].fillna("Not Available")
df["title"] = df["title"].fillna("Not Available")

# Sidebar filters
st.sidebar.header("Job Filters")

roles = sorted(df["title"].unique())
locations = sorted(df["location"].unique())

selected_roles = st.sidebar.multiselect("Job Roles", roles)
selected_locations = st.sidebar.multiselect("Locations", locations)

min_score = st.sidebar.slider(
    "Minimum Match Score (%)",
    0, 100, 0
)

filtered = df.copy()

if selected_roles:
    filtered = filtered[filtered["title"].isin(selected_roles)]

if selected_locations:
    filtered = filtered[filtered["location"].isin(selected_locations)]

filtered = filtered[filtered["tfidf_score"] >= min_score]

filtered = filtered.sort_values(
    "tfidf_score",
    ascending=False
)

# Overview
st.subheader("Matching Overview")

c1, c2, c3 = st.columns(3)

c1.metric("Available Jobs", f"{len(filtered):,}")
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

# Recommendations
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

st.caption("SkillOrbit | AI-Powered Job Matching")