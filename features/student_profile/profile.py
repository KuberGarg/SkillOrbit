import streamlit as st
from features.student_profile.profile_service import register_student,login_student

def show_profile_form():
    st.title("SkillOrbit - Student Account")

    if "student" not in st.session_state:
        st.session_state.student=None

    if st.session_state.student:
        student=st.session_state.student
        st.success(f"Welcome, {student['full_name']}!")
        st.write("Student ID:",student["student_id"])

        if st.button("Logout"):
            st.session_state.student=None
            st.rerun()
        return

    register_tab,login_tab=st.tabs(["Register","Login"])

    with register_tab:
        st.subheader("Create Student Account")

        with st.form("registration_form"):
            full_name=st.text_input("Full Name")
            email=st.text_input("Email")
            phone=st.text_input("Phone")
            city=st.text_input("City")
            college_name=st.text_input("College Name")
            degree=st.selectbox("Degree",["B.Tech","BCA","MCA","B.Sc","M.Sc","Other"])
            branch=st.text_input("Branch")
            current_year=st.selectbox("Current Year",[1,2,3,4])
            cgpa=st.number_input("CGPA",min_value=0.0,max_value=10.0,step=0.1)
            password=st.text_input("Password",type="password")
            confirm_password=st.text_input("Confirm Password",type="password")

            submit=st.form_submit_button("Register")

            if submit:
                if not all([full_name,email,phone,city,college_name,branch,password]):
                    st.error("Please fill all required fields")
                elif "@" not in email or "." not in email:
                    st.error("Enter a valid email address")
                elif len(password)<8:
                    st.error("Password must contain at least 8 characters")
                elif password!=confirm_password:
                    st.error("Passwords do not match")
                else:
                    success,message=register_student(
                        full_name,email,phone,city,college_name,
                        degree,branch,current_year,cgpa,password
                    )
                    if success:
                        st.success(message)
                    else:
                        st.error(message)

    with login_tab:
        st.subheader("Student Login")

        with st.form("login_form"):
            email=st.text_input("Email Address",key="login_email")
            password=st.text_input("Password",type="password",key="login_password")
            submit=st.form_submit_button("Login")

            if submit:
                if not email or not password:
                    st.error("Enter email and password")
                else:
                    student,message=login_student(email,password)
                    if student:
                        st.session_state.student=student
                        st.success(message)
                        st.rerun()
                    else:
                        st.error(message)