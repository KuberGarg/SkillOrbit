import re
import spacy
from features.resume.skill_dictionary import validate_resume_skills

nlp = spacy.load("en_core_web_sm")

TECHNICAL_SKILLS = {
    "python": "Python", "java": "Java", "c++": "C++",
    "sql": "SQL", "mysql": "MySQL", "postgresql": "PostgreSQL",
    "mongodb": "MongoDB", "html": "HTML", "css": "CSS",
    "javascript": "JavaScript", "js": "JavaScript",
    "react": "React", "react.js": "React",
    "node.js": "Node.js", "nodejs": "Node.js",
    "flask": "Flask", "django": "Django",
    "streamlit": "Streamlit", "machine learning": "Machine Learning",
    "ml": "Machine Learning", "deep learning": "Deep Learning",
    "data science": "Data Science", "data analysis": "Data Analysis",
    "pandas": "Pandas", "numpy": "NumPy",
    "scikit-learn": "Scikit-learn", "sklearn": "Scikit-learn",
    "tensorflow": "TensorFlow", "pytorch": "PyTorch",
    "power bi": "Power BI", "powerbi": "Power BI",
    "tableau": "Tableau", "excel": "Excel",
    "aws": "AWS", "azure": "Azure", "docker": "Docker",
    "kubernetes": "Kubernetes", "linux": "Linux",
    "git": "Git", "github": "GitHub", "nlp": "NLP",
    "computer vision": "Computer Vision", "statistics": "Statistics"
}

SOFT_SKILLS = {
    "communication": "Communication",
    "leadership": "Leadership",
    "teamwork": "Teamwork",
    "problem solving": "Problem Solving",
    "critical thinking": "Critical Thinking",
    "time management": "Time Management",
    "adaptability": "Adaptability",
    "creativity": "Creativity",
    "decision making": "Decision Making"
}

HEADINGS = [
    "education", "skills", "technical skills", "soft skills",
    "projects", "certifications", "certificates", "experience",
    "work experience", "internships", "achievements",
    "summary", "profile"
]


def extract_email(text):
    result = re.findall(
        r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b', text
    )
    return result[0] if result else ""


def extract_phone(text):
    result = re.findall(
        r'(?<!\w)(?:\+?\d{1,3}[-.\s]?)?(?:\d[-.\s]?){10}(?!\d)',
        text
    )
    return result[0].strip() if result else ""


def extract_name(text):
    for line in text.splitlines()[:8]:
        line = line.strip()
        if line and len(line.split()) <= 4 and not re.search(r'[@\d]', line):
            doc = nlp(line)
            if any(e.label_ == "PERSON" for e in doc.ents):
                return line
    return ""


def extract_education(text):
    patterns = [
        r'\bB\.?\s?Tech\b', r'\bM\.?\s?Tech\b', r'\bBCA\b',
        r'\bMCA\b', r'\bB\.?\s?Sc\b', r'\bM\.?\s?Sc\b',
        r'\bMBA\b', r'\bPh\.?D\b', r'\bBBA\b',
        r'\bB\.?\s?E\b', r'\bM\.?\s?E\b',
        r'\bB\.?\s?Com\b', r'\bM\.?\s?Com\b'
    ]
    return list(dict.fromkeys(
        m for p in patterns for m in re.findall(p, text, re.I)
    ))


def extract_skills(text):
    text = text.lower()
    technical, soft = set(), set()

    for skill, name in TECHNICAL_SKILLS.items():
        pattern = r'(?<![a-z0-9])' + re.escape(skill) + r'(?![a-z0-9])'
        if re.search(pattern, text):
            technical.add(name)

    for skill, name in SOFT_SKILLS.items():
        pattern = r'(?<![a-z0-9])' + re.escape(skill) + r'(?![a-z0-9])'
        if re.search(pattern, text):
            soft.add(name)

    return sorted(technical), sorted(soft)


def extract_section(text, section_names):
    result, collecting = [], False

    for line in text.splitlines():
        clean = line.strip()
        heading = clean.lower().strip(" :#-*0123456789.")

        if heading in section_names:
            collecting = True
        elif heading in HEADINGS:
            collecting = False
        elif collecting and clean:
            result.append(clean)

    return result


def analyze_resume(text):
    if not isinstance(text, str) or not text.strip():
        return {
            "name": "", "email": "", "phone": "",
            "education": [], "technical_skills": [],
            "soft_skills": [], "unrecognized_technical_skills": [],
            "unrecognized_soft_skills": [],
            "projects": [], "certifications": [], "experience": []
        }

    technical, soft = extract_skills(text)
    skills = validate_resume_skills(technical, soft)

    return {
        "name": extract_name(text),
        "email": extract_email(text),
        "phone": extract_phone(text),
        "education": extract_education(text),
        **skills,
        "projects": extract_section(text, ["projects", "project"]),
        "certifications": extract_section(
            text, ["certifications", "certificates", "certification"]
        ),
        "experience": extract_section(
            text, ["experience", "work experience", "internships"]
        )
    }
