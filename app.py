import streamlit as st
from features.student_profile.profile import show_profile_form

st.set_page_config(page_title="SkillOrbit",page_icon="🎓",layout="wide")

show_profile_form()