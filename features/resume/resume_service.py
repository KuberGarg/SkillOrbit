import fitz
import os
import uuid
from pathlib import Path
from docx import Document
from database.connection import create_connection

BASE_DIR = Path(__file__).resolve().parents[2]
RESUME_DIR = BASE_DIR / "storage" / "resumes"
MAX_SIZE = 5 * 1024 * 1024


# Extract text from PDF and DOCX
def extract_text(file_path):
    extension = Path(file_path).suffix.lower()
    text = ""

    if extension == ".pdf":
        with fitz.open(file_path) as pdf:
            for page in pdf:
                text += page.get_text() + "\n"

    elif extension == ".docx":
        document = Document(file_path)
        for paragraph in document.paragraphs:
            text += paragraph.text + "\n"

    return text.strip()


# Upload resume
def upload_resume(uploaded_file, student_id):
    extension = Path(uploaded_file.name).suffix.lower()

    if extension not in [".pdf", ".docx"]:
        return False, "Only PDF and DOCX files allowed", None

    if uploaded_file.size > MAX_SIZE:
        return False, "File size must be below 5 MB", None

    RESUME_DIR.mkdir(parents=True, exist_ok=True)

    saved_name = f"{uuid.uuid4().hex}{extension}"
    file_path = RESUME_DIR / saved_name

    try:
        with open(file_path, "wb") as file:
            file.write(uploaded_file.getbuffer())

        text = extract_text(file_path)

        if not text:
            os.remove(file_path)
            return False, "No readable text found", None

        connection = create_connection()

        if not connection:
            os.remove(file_path)
            return False, "Database connection failed", None

        cursor = connection.cursor()

        cursor.execute(
            """INSERT INTO student_resumes
            (student_id, file_name, file_path)
            VALUES (%s, %s, %s)""",
            (
                student_id,
                uploaded_file.name,
                str(file_path.relative_to(BASE_DIR))
            )
        )

        connection.commit()

        return True, "Resume uploaded successfully", text

    except Exception as e:
        if file_path.exists():
            os.remove(file_path)
        return False, str(e), None

    finally:
        if "cursor" in locals():
            cursor.close()
        if "connection" in locals() and connection:
            connection.close()


# Save reviewed resume information
def save_resume_data(student_id, data):
    connection = create_connection()

    if not connection:
        return False, "Database connection failed"

    cursor = connection.cursor()

    try:
        # Update student information
        cursor.execute(
            """UPDATE students
            SET full_name=%s, phone=%s
            WHERE student_id=%s""",
            (data["name"], data["phone"], student_id)
        )

        # Update skills
        cursor.execute(
            "DELETE FROM student_skills WHERE student_id=%s",
            (student_id,)
        )

        for skill in data["technical_skills"]:
            cursor.execute(
                """INSERT INTO student_skills
                (student_id, skill_name, skill_type)
                VALUES (%s, %s, 'Technical')""",
                (student_id, skill)
            )

        for skill in data["soft_skills"]:
            cursor.execute(
                """INSERT INTO student_skills
                (student_id, skill_name, skill_type)
                VALUES (%s, %s, 'Soft')""",
                (student_id, skill)
            )

        # Update projects
        cursor.execute(
            "DELETE FROM student_projects WHERE student_id=%s",
            (student_id,)
        )

        for project in data["projects"]:
            cursor.execute(
                """INSERT INTO student_projects
                (student_id, project_name)
                VALUES (%s, %s)""",
                (student_id, project)
            )

        # Update certifications
        cursor.execute(
            "DELETE FROM student_certifications WHERE student_id=%s",
            (student_id,)
        )

        for cert in data["certifications"]:
            cursor.execute(
                """INSERT INTO student_certifications
                (student_id, certification_name)
                VALUES (%s, %s)""",
                (student_id, cert)
            )

        connection.commit()
        return True, "Resume information saved successfully!"

    except Exception as e:
        connection.rollback()
        return False, str(e)

    finally:
        cursor.close()
        connection.close()