import fitz
import os
import uuid
from pathlib import Path
from io import BytesIO
from docx import Document
from database.connection import create_connection

BASE_DIR=Path(__file__).resolve().parents[2]
RESUME_DIR=BASE_DIR/"storage"/"resumes"
MAX_SIZE=5*1024*1024

def extract_text(file_path):
    extension=Path(file_path).suffix.lower()
    text=""

    if extension==".pdf":
        with fitz.open(file_path) as pdf:
            for page in pdf:
                text+=page.get_text()+"\n"

    elif extension==".docx":
        document=Document(file_path)
        for paragraph in document.paragraphs:
            text+=paragraph.text+"\n"

    return text.strip()

def upload_resume(uploaded_file,student_id):
    extension=Path(uploaded_file.name).suffix.lower()

    if extension not in [".pdf",".docx"]:
        return False,"Only PDF and DOCX files are allowed",None

    if uploaded_file.size>MAX_SIZE:
        return False,"File size must be below 5 MB",None

    RESUME_DIR.mkdir(parents=True,exist_ok=True)

    saved_name=f"{uuid.uuid4().hex}{extension}"
    file_path=RESUME_DIR/saved_name

    try:
        with open(file_path,"wb") as file:
            file.write(uploaded_file.getbuffer())

        text=extract_text(file_path)

        if not text:
            os.remove(file_path)
            return False,"No readable text found in the resume",None

        connection=create_connection()
        if not connection:
            os.remove(file_path)
            return False,"Database connection failed",None

        cursor=connection.cursor()

        cursor.execute(
            "INSERT INTO student_resumes (student_id,file_name,file_path) VALUES (%s,%s,%s)",
            (student_id,uploaded_file.name,str(file_path.relative_to(BASE_DIR)))
        )

        connection.commit()
        return True,"Resume uploaded and text extracted successfully",text

    except Exception as e:
        if file_path.exists():
            os.remove(file_path)
        return False,str(e),None

    finally:
        if 'connection' in locals() and connection:
            cursor.close()
            connection.close()