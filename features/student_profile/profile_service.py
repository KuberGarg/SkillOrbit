from database.connection import create_connection
from werkzeug.security import generate_password_hash, check_password_hash


def register_student(name, email, password):
    con = create_connection()
    if not con:
        return False, "Database connection failed"

    cur = con.cursor()
    try:
        cur.execute("SELECT student_id FROM students WHERE email=%s", (email,))
        if cur.fetchone():
            return False, "Email already registered"

        cur.execute(
            "INSERT INTO students (full_name,email,password_hash) VALUES (%s,%s,%s)",
            (name, email, generate_password_hash(password))
        )
        cur.execute(
            "INSERT INTO academic_details (student_id) VALUES (%s)",
            (cur.lastrowid,)
        )
        con.commit()
        return True, "Registration successful!"

    except Exception as e:
        con.rollback()
        return False, str(e)
    finally:
        cur.close()
        con.close()


def login_student(email, password):
    con = create_connection()
    if not con:
        return None, "Database connection failed"

    cur = con.cursor(dictionary=True)
    try:
        cur.execute(
            "SELECT student_id,full_name,email,password_hash FROM students WHERE email=%s",
            (email,)
        )
        student = cur.fetchone()

        if student and check_password_hash(student["password_hash"], password):
            return student, "Login successful"
        return None, "Invalid email or password"
    finally:
        cur.close()
        con.close()


def get_profile(sid):
    con = create_connection()
    cur = con.cursor(dictionary=True)
    try:
        cur.execute("""
            SELECT s.full_name,s.email,s.phone,s.city,
                   a.college_name,a.degree,a.branch,a.current_year,a.cgpa
            FROM students s
            LEFT JOIN academic_details a ON s.student_id=a.student_id
            WHERE s.student_id=%s
        """, (sid,))
        return cur.fetchone()
    finally:
        cur.close()
        con.close()


def update_profile(sid, data):
    con = create_connection()
    cur = con.cursor()
    try:
        cur.execute("""
            UPDATE students SET full_name=%s,phone=%s,city=%s
            WHERE student_id=%s
        """, (data["name"], data["phone"], data["city"], sid))

        cur.execute("""
            UPDATE academic_details
            SET college_name=%s,degree=%s,branch=%s,current_year=%s,cgpa=%s
            WHERE student_id=%s
        """, (
            data["college"], data["degree"], data["branch"],
            data["year"], data["cgpa"], sid
        ))

        con.commit()
        return True, "Profile updated successfully!"
    except Exception as e:
        con.rollback()
        return False, str(e)
    finally:
        cur.close()
        con.close()


def get_student_records(sid):
    con = create_connection()
    cur = con.cursor(dictionary=True)
    try:
        result = {}
        for key, table, column in [
            ("skills", "student_skills", "skill_name"),
            ("projects", "student_projects", "project_name"),
            ("certifications", "student_certifications", "certification_name")
        ]:
            cur.execute(
                f"SELECT {column} AS name FROM {table} WHERE student_id=%s",
                (sid,)
            )
            result[key] = [row["name"] for row in cur.fetchall()]
        return result
    finally:
        cur.close()
        con.close()


def update_student_records(sid, data):
    con = create_connection()
    cur = con.cursor()
    try:
        cur.execute("DELETE FROM student_skills WHERE student_id=%s", (sid,))
        for skill in data["technical"]:
            cur.execute(
                "INSERT INTO student_skills (student_id,skill_name,skill_type) VALUES (%s,%s,'Technical')",
                (sid, skill)
            )
        for skill in data["soft"]:
            cur.execute(
                "INSERT INTO student_skills (student_id,skill_name,skill_type) VALUES (%s,%s,'Soft')",
                (sid, skill)
            )

        cur.execute("DELETE FROM student_projects WHERE student_id=%s", (sid,))
        for project in data["projects"]:
            cur.execute(
                "INSERT INTO student_projects (student_id,project_name) VALUES (%s,%s)",
                (sid, project)
            )

        cur.execute("DELETE FROM student_certifications WHERE student_id=%s", (sid,))
        for cert in data["certifications"]:
            cur.execute(
                "INSERT INTO student_certifications (student_id,certification_name) VALUES (%s,%s)",
                (sid, cert)
            )

        con.commit()
        return True, "Information updated successfully!"
    except Exception as e:
        con.rollback()
        return False, str(e)
    finally:
        cur.close()
        con.close()