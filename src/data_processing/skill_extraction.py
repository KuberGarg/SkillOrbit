import pandas as pd 
import re
from pathlib import Path

BASE =Path(__file__).resolve().parents[1]
DATA=BASE/"data"/"processed"

# Common technical skills
SKILLS=[
    "python", "java", "c++", "c", "sql","machine learning", "deep learning","data science", "data analysis","pandas", "numpy", "matplotlib",
    "scikit-learn", "tensorflow", "pytorch","html", "css", "javascript", "react","node.js", "flask", "django","aws", "azure", "google cloud",
    "docker", "kubernetes", "linux","git", "github", "jenkins","excel", "power bi", "tableau"
]

def extract_skills(text):
    if pd.isna(text):
        return []
    text=text.lower()
    found_skills=[]
    for skill in SKILLS:
        if re.search(r"\b" + re.escape(skill) + r"\b", text):
            found_skills.append(skill)

    return found_skills

resumes=pd.read_csv(DATA/"resumes_clean.csv")

resumes["extracted_skills"]=resumes["Resume"].apply(extract_skills)

resumes.to_csv(DATA/"resumes_with_skills.csv",index=False)

print(resumes[["Category","extracted_skills"]].head())