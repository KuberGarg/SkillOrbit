import re
import spacy

nlp = spacy.load("en_core_web_sm")

TECHNICAL_SKILLS = ["python", "java", "c++", "sql", "mysql", "machine learning", "deep learning", "data science", "data analysis", "pandas", "numpy", "scikit-learn", "tensorflow", "pytorch", "power bi", "tableau", "excel", "html", "css", "javascript", "react", "flask", "django", "streamlit", "aws", "azure", "docker", "git", "github", "nlp", "statistics"]

SOFT_SKILLS = ["communication", "leadership", "teamwork", "problem solving", "critical thinking", "time management", "adaptability", "creativity", "decision making"]

def extract_email(text):
    emails = re.findall(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b', text)
    return emails[0] if emails else ""

def extract_phone(text):
    phones = re.findall(r'(?<!\w)(?:\+?\d{1,3}[-.\s]?)?\d{10}(?!\d)', text)
    return phones[0].strip() if phones else ""

def extract_name(text):
    doc = nlp(text[:10000])
    for ent in doc.ents:
        if ent.label_ == "PERSON" and len(ent.text.split()) <= 4:
            return ent.text.strip()
        
    for line in text.splitlines()[:8]:
        line = line.strip()
        if line and len(line.split()) <= 4 and not re.search(r'[@\d]', line) and not any(w in line.lower() for w in ["resume", "curriculum vitae", "email", "phone"]):
            return line
    return ""


def extract_education(text):
    patterns = [r'\bB\.?\s?Tech\b', r'\bM\.?\s?Tech\b', r'\bBCA\b', r'\bMCA\b', r'\bB\.?\s?Sc\b', r'\bM\.?\s?Sc\b', r'\bMBA\b', r'\bPh\.?D\b', r'\bBBA\b']
    return list(dict.fromkeys(m for p in patterns for m in re.findall(p, text, re.I)))


def extract_skills(text):
    text = text.lower()
    technical = [s for s in TECHNICAL_SKILLS if re.search(r'(?<![a-z0-9+#])' + re.escape(s) + r'(?![a-z0-9+#])', text)]
    soft = [s for s in SOFT_SKILLS if re.search(r'(?<![a-z0-9])' + re.escape(s) + r'(?![a-z0-9])', text)]
    return technical, soft


def extract_section(text, section_names):
    headings = ["education", "skills", "technical skills", "soft skills", "projects", "certifications", "certificates", "experience", "work experience", "achievements", "internships", "summary", "profile"]
    collecting, result = False, []

    for line in text.splitlines():
        clean = line.strip()
        if not clean:
            continue
        heading = clean.lower().strip(" :#-*0123456789.")
        if heading in section_names:
            collecting = True
            continue
        
        if heading in headings:
            collecting = False
        if collecting:
            result.append(clean)
    return result

def analyze_resume(text):
    if not isinstance(text, str) or not text.strip():
        return {k: [] if k in ["education", "technical_skills", "soft_skills", "projects", "certifications", "experience"] else "" for k in ["name", "email", "phone", "education", "technical_skills", "soft_skills", "projects", "certifications", "experience"]}

    technical, soft = extract_skills(text)
    return {
        "name": extract_name(text),
        "email": extract_email(text),
        "phone": extract_phone(text),
        "education": extract_education(text),
        "technical_skills": technical,
        "soft_skills": soft,
        "projects": extract_section(text, ["projects", "project"]),
        "certifications": extract_section(text, ["certifications", "certificates", "certification"]),
        "experience": extract_section(text, ["experience", "work experience", "internships"])
    }
