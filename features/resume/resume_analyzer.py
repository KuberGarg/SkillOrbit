import spacy
import re

nlp = spacy.load("en_core_web_sm")

def extract_email(text):
    emails = re.findall( r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b',text)
    return emails[0] if emails else ""

def extract_phone(text):
    phones = re.findall(r'(?<!\w)(?:\+?\d{1,3}[-.\s]?)?(?:\d[-.\s]?){9,12}(?!\w)',text)
    return phones[0].strip() if phones else ""

def extract_name(text):
    doc = nlp(text[:10000])
    for entity in doc.ents:
        if entity.label_ == "PERSON":
            name = entity.text.strip()
            if len(name.split()) <= 4:
                return name
    return ""

def extract_education(text):
    education = []
    patterns = [ r'\bB\.?\s?Tech\b',r'\bM\.?\s?Tech\b',r'\bBCA\b',r'\bMCA\b',r'\bB\.?\s?Sc\b',r'\bM\.?\s?Sc\b',r'\bMBA\b',r'\bPh\.?D\b']

    for pattern in patterns:
        matches = re.findall(pattern, text, re.IGNORECASE)
        education.extend(matches)
    return list(dict.fromkeys(education))


def extract_section(text, section_names):
    lines = text.splitlines()
    collecting = False
    result = []

    headings = ["education", "skills", "technical skills","soft skills", "projects", "certifications","experience", "work experience","achievements", "internships","summary", "profile"]

    for line in lines:
        clean_line = line.strip()
        if not clean_line:
            continue
        heading = clean_line.lower().strip(" :#-")
        if heading in section_names:
            collecting = True
            continue

        if heading in headings:
            collecting = False

        if collecting:
            result.append(clean_line)
    return result