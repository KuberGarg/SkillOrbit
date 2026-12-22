import streamlit as st

from features.student_profile.profile_service import *
from features.resume.resume_service import upload_resume, save_resume_data
from features.resume.resume_analyzer import analyze_resume


def show_auth_page():

    st.title("🎓 SkillOrbit")
    st.subheader("Your AI-powered Internship & Job Matching Platform")

    if "student" not in st.session_state:
        st.session_state.student = None

    if "resume_data" not in st.session_state:
        st.session_state.resume_data = None

    tab1, tab2 = st.tabs(["Register", "Login"])

    with tab1:
        with st.form("register"):
            name = st.text_input("Full Name")
            email = st.text_input("Email")
            password = st.text_input("Password", type="password")
            confirm = st.text_input("Confirm Password", type="password")

            if st.form_submit_button("Register"):
                if not all([name, email, password, confirm]):
                    st.error("Fill all fields.")
                elif len(password) < 8 or password != confirm:
                    st.error("Check your password.")
                else:
                    ok, msg = register_student(name, email, password)
                    (st.success if ok else st.error)(msg)

    with tab2:
        with st.form("login"):
            email = st.text_input("Email", key="login_email")
            password = st.text_input(
                "Password", type="password", key="login_password"
            )

            if st.form_submit_button("Login"):
                student, msg = login_student(email, password)

                if student:
                    st.session_state.student = student
                    st.rerun()
                else:
                    st.error(msg)


def show_resume_profile():

    if not st.session_state.get("student"):
        st.warning("Please login first.")
        st.stop()

    sid = st.session_state.student["student_id"]

    st.title("📄 Resume & Profile")
    st.caption("Manage your personal information, resume and career preferences.")

    tab1, tab2, tab3, tab4 = st.tabs([
        "Personal Profile",
        "Resume Analyzer",
        "Skills & Projects",
        "Career Preferences"
    ])

    # PERSONAL PROFILE
    with tab1:

        p = get_profile(sid)

        with st.form("profile_form"):

            name = st.text_input("Full Name", p["full_name"] or "")
            email = st.text_input("Email", p["email"] or "", disabled=True)
            phone = st.text_input("Phone", p["phone"] or "")
            city = st.text_input("City", p["city"] or "")
            college = st.text_input("College", p["college_name"] or "")
            degree = st.text_input("Degree", p["degree"] or "")
            branch = st.text_input("Branch", p["branch"] or "")
            year = st.number_input(
                "Current Year", 1, 6, p["current_year"] or 1
            )
            cgpa = st.number_input(
                "CGPA", 0.0, 10.0, float(p["cgpa"] or 0)
            )

            if st.form_submit_button("Save Profile"):

                data = {
                    "name": name,
                    "phone": phone,
                    "city": city,
                    "college": college,
                    "degree": degree,
                    "branch": branch,
                    "year": year,
                    "cgpa": cgpa
                }

                ok, msg = update_profile(sid, data)
                (st.success if ok else st.error)(msg)

    # RESUME ANALYZER
    with tab2:

        st.subheader("Upload and Analyze Your Resume")

        file = st.file_uploader(
            "Upload PDF or DOCX",
            type=["pdf", "docx"]
        )

        if st.button("Upload and Analyze"):

            if file:
                ok, msg, text = upload_resume(file, sid)

                if ok:
                    st.session_state.resume_data = analyze_resume(text)
                    st.success(msg)
                else:
                    st.error(msg)
            else:
                st.warning("Please select a resume first.")

        if st.session_state.get("resume_data"):

            d = st.session_state.resume_data

            with st.form("resume_form"):

                name = st.text_input("Name", d["name"])
                phone = st.text_input("Phone", d["phone"])

                technical = st.text_area(
                    "Technical Skills",
                    "\n".join(d["technical_skills"])
                )

                soft = st.text_area(
                    "Soft Skills",
                    "\n".join(d["soft_skills"])
                )

                projects = st.text_area(
                    "Projects",
                    "\n".join(d["projects"])
                )

                certs = st.text_area(
                    "Certifications",
                    "\n".join(d["certifications"])
                )

                if st.form_submit_button("Save Resume Information"):

                    updated = {
                        "name": name,
                        "phone": phone,
                        "technical_skills": [
                            x.strip() for x in technical.splitlines() if x.strip()
                        ],
                        "soft_skills": [
                            x.strip() for x in soft.splitlines() if x.strip()
                        ],
                        "projects": [
                            x.strip() for x in projects.splitlines() if x.strip()
                        ],
                        "certifications": [
                            x.strip() for x in certs.splitlines() if x.strip()
                        ]
                    }

                    ok, msg = save_resume_data(sid, updated)

                    if ok:
                        st.session_state.resume_data = updated
                        st.success(msg)
                    else:
                        st.error(msg)

    # SKILLS AND PROJECTS
    with tab3:

        r = get_student_records(sid)

        with st.form("records_form"):

            technical = st.text_area(
                "Technical Skills", "\n".join(r["technical"])
            )

            soft = st.text_area(
                "Soft Skills", "\n".join(r["soft"])
            )

            projects = st.text_area(
                "Projects", "\n".join(r["projects"])
            )

            certs = st.text_area(
                "Certifications", "\n".join(r["certifications"])
            )

            if st.form_submit_button("Save Changes"):

                data = {
                    "technical": [
                        x.strip() for x in technical.splitlines() if x.strip()
                    ],
                    "soft": [
                        x.strip() for x in soft.splitlines() if x.strip()
                    ],
                    "projects": [
                        x.strip() for x in projects.splitlines() if x.strip()
                    ],
                    "certifications": [
                        x.strip() for x in certs.splitlines() if x.strip()
                    ]
                }

                ok, msg = update_student_records(sid, data)
                (st.success if ok else st.error)(msg)

    # CAREER PREFERENCES
    with tab4:

        p = get_preferences(sid)

        domains = [
            "Data Science", "Machine Learning", "AI",
            "Web Development", "Data Analytics", "Other"
        ]

        options = ["Any", "Remote", "On-site", "Hybrid"]

        with st.form("career_form"):

            domain = st.selectbox(
                "Preferred Domain",
                domains,
                index=domains.index(p["preferred_domain"])
                if p.get("preferred_domain") in domains else 0
            )

            role = st.text_input(
                "Preferred Job Role", p.get("preferred_role", "")
            )

            location = st.text_input(
                "Preferred Location", p.get("preferred_location", "")
            )

            work = st.selectbox(
                "Work Preference",
                options,
                index=options.index(p.get("work_preference", "Any"))
                if p.get("work_preference", "Any") in options else 0
            )

            if st.form_submit_button("Save Preferences"):

                ok, msg = save_preferences(
                    sid, domain, role, location, work
                )

                (st.success if ok else st.error)(msg)