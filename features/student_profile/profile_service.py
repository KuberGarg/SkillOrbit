
from database.connection import create_connection
from werkzeug.security import generate_password_hash, check_password_hash

def register_student(full_name,email,phone,city,college_name,degree,branch,current_year,cgpa,password):
    connection=create_connection()
    if not connection:
        return False,"Database connection failed"
    cursor=connection.cursor()
    try:
        cursor.execute("SELECT student_id FROM students WHERE email=%s",(email,))
        if cursor.fetchone():
            return False,"Email already registered"
        password_hash=generate_password_hash(password)
        cursor.execute(
            "INSERT INTO students (full_name,email,phone,city,password_hash) VALUES (%s,%s,%s,%s,%s)",
            (full_name,email,phone,city,password_hash)
        )
        student_id=cursor.lastrowid
        cursor.execute(
            "INSERT INTO academic_details (student_id,college_name,degree,branch,current_year,cgpa) VALUES (%s,%s,%s,%s,%s,%s)",
            (student_id,college_name,degree,branch,current_year,cgpa)
        )
        connection.commit()
        return True,"Registration successful"
    except Exception as e:
        connection.rollback()
        return False,str(e)
    finally:
        cursor.close()
        connection.close()

def login_student(email,password):
    connection=create_connection()
    if not connection:
        return None,"Database connection failed"
    cursor=connection.cursor(dictionary=True)
    try:
        cursor.execute(
            "SELECT student_id,full_name,password_hash FROM students WHERE email=%s",
            (email,)
        )
        student=cursor.fetchone()
        if student and student["password_hash"] and check_password_hash(student["password_hash"],password):
            return student,"Login successful"
        return None,"Invalid email or password"
    except Exception as e:
        return None,str(e)
    finally:
        cursor.close()
        connection.close()
