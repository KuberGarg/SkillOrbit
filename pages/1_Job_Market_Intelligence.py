import streamlit as st
import pandas as pd
from pathlib import Path

st.set_page_config(page_title="Job Market Intelligence", page_icon="📊", layout="wide")

DATA = Path(__file__).resolve().parents[1] / "data/processed/linkedin_jobs_with_skills.csv"

@st.cache_data
def load_data():
    return pd.read_csv(DATA, usecols=[
        "job_id", "title", "company_name", "location",
        "formatted_work_type", "formatted_experience_level",
        "extracted_skills"
    ])

df = load_data()

st.title("📊 Job Market Intelligence")
st.caption("Explore and compare real-world job-market trends.")

# Filters
st.sidebar.header("Filters")
roles = sorted(df["title"].dropna().unique())
locations = sorted(df["location"].dropna().unique())

selected_roles = st.sidebar.multiselect("Job Roles", roles)
selected_locations = st.sidebar.multiselect("Locations", locations)

filtered = df.copy()

if selected_roles:
    filtered = filtered[filtered["title"].isin(selected_roles)]

if selected_locations:
    filtered = filtered[filtered["location"].isin(selected_locations)]

# KPIs
st.subheader("Market Overview")
c1, c2, c3, c4 = st.columns(4)

c1.metric("Total Jobs", f"{len(filtered):,}")
c2.metric("Job Roles", f"{filtered['title'].nunique():,}")
c3.metric("Companies", f"{filtered['company_name'].nunique():,}")
c4.metric("Locations", f"{filtered['location'].nunique():,}")

st.divider()

# Job roles
st.header("💼 Top Job Roles")
role_data = filtered["title"].value_counts().head(15)
st.bar_chart(role_data, horizontal=True)

# Companies
st.header("🏢 Top Hiring Companies")
company_data = filtered["company_name"].value_counts().head(15)
st.bar_chart(company_data, horizontal=True)

# Skills
st.header("🛠️ Technical Skill Demand")

soft_skills = ["communication", "leadership", "problem solving"]

skill_data = (
    filtered[["job_id", "extracted_skills"]]
    .dropna()
    .assign(skill=lambda x: x["extracted_skills"].str.split(","))
    .explode("skill")
)

skill_data["skill"] = skill_data["skill"].str.strip().str.lower()
skill_data = skill_data[~skill_data["skill"].isin(soft_skills)]
skill_data = skill_data.drop_duplicates(["job_id", "skill"])

skill_counts = skill_data["skill"].value_counts().head(20)
st.bar_chart(skill_counts, horizontal=True)

# Locations
st.header("📍 Top Job Locations")
location_data = filtered["location"].value_counts().head(15)
st.bar_chart(location_data, horizontal=True)

# Employment type
st.header("📋 Employment Type Comparison")
work_data = filtered["formatted_work_type"].value_counts()
st.bar_chart(work_data)

# Experience level
st.header("🎓 Experience Level Comparison")
experience_data = filtered["formatted_experience_level"].value_counts()
st.bar_chart(experience_data)

# Detailed comparison
st.divider()
st.header("📑 Filtered Job Data")
st.dataframe(filtered, use_container_width=True, hide_index=True)

st.download_button(
    "Download Filtered Data",
    filtered.to_csv(index=False),
    "filtered_jobs.csv",
    "text/csv"
)

st.caption("SkillOrbit | Job Market Intelligence")