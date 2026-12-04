import streamlit as st
import pandas as pd
from pathlib import Path

st.set_page_config(page_title="Job Market Intelligence", page_icon="📊", layout="wide")

BASE = Path(__file__).resolve().parents[1] / "reports" / "analysis"

@st.cache_data
def load(file):
    return pd.read_csv(BASE / file)

roles = load("top_job_roles.csv")
companies = load("top_hiring_companies.csv")
locations = load("top_job_locations.csv")
skills = load("top_technical_skills.csv")
employment = load("employment_type_distribution.csv")
experience = load("experience_level_distribution.csv")

st.title("📊 Job Market Intelligence")
st.caption("Explore job-market trends from LinkedIn job postings.")

# KPIs
cols = st.columns(4)
for col, label, value in zip(cols,
    ["Total Jobs", "Unique Roles", "Companies", "Locations"],
    ["123,842", "71,531", "24,417", "8,526"]):
    col.metric(label, value)

# Filters
st.sidebar.header("Filters")
r = st.sidebar.multiselect("Job Roles", roles["Job Role"], default=roles["Job Role"])
l = st.sidebar.multiselect("Locations", locations["Location"], default=locations["Location"])

# Job roles
st.header("💼 Job Role Analysis")
c1, c2 = st.columns(2)
with c1:
    st.bar_chart(roles[roles["Job Role"].isin(r)].set_index("Job Role")["Job Count"], horizontal=True)
with c2:
    st.dataframe(roles[roles["Job Role"].isin(r)], use_container_width=True, hide_index=True)

# Companies
st.header("🏢 Top Hiring Companies")
c1, c2 = st.columns(2)
with c1:
    st.bar_chart(companies.head(10).set_index("Company")["Job Postings"], horizontal=True)
with c2:
    st.dataframe(companies, use_container_width=True, hide_index=True)

# Skills
st.header("🛠️ Technical Skill Demand")
c1, c2 = st.columns(2)
with c1:
    st.bar_chart(skills.head(15).set_index("Technical Skill")["Job Postings"], horizontal=True)
with c2:
    st.dataframe(skills, use_container_width=True, hide_index=True)

# Locations
st.header("📍 Location Analysis")
c1, c2 = st.columns(2)
with c1:
    st.bar_chart(locations[locations["Location"].isin(l)].set_index("Location")["Job Postings"], horizontal=True)
with c2:
    st.dataframe(locations[locations["Location"].isin(l)], use_container_width=True, hide_index=True)

# Employment
st.header("📋 Employment Type")
c1, c2 = st.columns(2)
with c1:
    st.bar_chart(employment.set_index("Employment Type")["Job Postings"])
with c2:
    st.dataframe(employment, use_container_width=True, hide_index=True)

# Experience
st.header("🎓 Experience Level")
c1, c2 = st.columns(2)
with c1:
    st.bar_chart(experience.set_index("Experience Level")["Job Postings"])
with c2:
    st.dataframe(experience, use_container_width=True, hide_index=True)

st.divider()
st.caption("SkillOrbit | Job Market Intelligence")