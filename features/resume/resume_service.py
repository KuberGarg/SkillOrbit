import fitz
import os
import uuid
from pathlib import Path
from docx import Document
from database.connection import create_connection

BASE_DIR = Path(__file__).resolve().parents[2]
RESUME_DIR = BASE_DIR / "storage" / "resumes"
MAX_SIZE = 5 * 1024 * 1024


def extract_text(file_path):
    extension = Path(file_path).suffix.lower()
    text = ""

    try:
        if extension == ".pdf":
            with fitz.open(file_path) as pdf:
                text = "\n".join(page.get_text() for page in pdf)

        elif extension == ".docx":
            doc = Document(file_path)
            parts = [p.text for p in doc.paragraphs]

            for table in doc.tables:
                for row in table.rows:
                    parts.append(" ".join(cell.text for cell in row.cells))

            text = "\n".join(parts)

    except Exception:
        return ""

    return text.strip()


def upload_resume(uploaded_file, student_id):
    extension = Path(uploaded_file.name).suffix.lower()

    if extension not in [".pdf", ".docx"]:
        return False, "Only PDF and DOCX files allowed", None

    if uploaded_file.size == 0 or uploaded_file.size > MAX_SIZE:
        return False, "File must be below 5 MB and not empty", None

    RESUME_DIR.mkdir(parents=True, exist_ok=True)
    file_path = RESUME_DIR / f"{uuid.uuid4().hex}{extension}"

    connection = None
    cursor = None

    try:
        with open(file_path, "wb") as file:
            file.write(uploaded_file.getbuffer())

        text = extract_text(file_path)

        if not text:
            return False, "No readable text found in resume", None

        connection = create_connection()

        if not connection:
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
        if connection:
            connection.rollback()
        return False, str(e), None

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()

        if file_path.exists() and not connection:
            file_path.unlink()


def get_latest_resume_text(student_id):
    connection = create_connection()

    if not connection:
        return None

    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            SELECT file_path
            FROM student_resumes
            WHERE student_id = %s
            ORDER BY uploaded_at DESC
            LIMIT 1
            """,
            (student_id,)
        )

        result = cursor.fetchone()

        if not result:
            return None

        file_path = BASE_DIR / result[0]

        if not file_path.exists():
            return None

        text = extract_text(file_path)

        return text if text else None

    except Exception:
        return None

    finally:
        cursor.close()
        connection.close()


def save_resume_data(student_id, data):
    connection = create_connection()

    if not connection:
        return False, "Database connection failed"

    cursor = connection.cursor()

    try:
        cursor.execute(
            "UPDATE students SET full_name=%s, phone=%s WHERE student_id=%s",
            (data["name"], data["phone"], student_id)
        )

        for table in [
            "student_skills",
            "student_projects",
            "student_certifications"
        ]:
            cursor.execute(
                f"DELETE FROM {table} WHERE student_id=%s",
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

        for project in data["projects"]:
            cursor.execute(
                """INSERT INTO student_projects
                (student_id, project_name) VALUES (%s, %s)""",
                (student_id, project)
            )

        for cert in data["certifications"]:
            cursor.execute(
                """INSERT INTO student_certifications
                (student_id, certification_name) VALUES (%s, %s)""",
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