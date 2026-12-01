import sys
from pathlib import Path

# Add SkillOrbit root directory to Python path
ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from features.resume.resume_analyzer import analyze_resume

sample_resume = """
Rahul Sharma

Email: rahul.sharma@gmail.com
Phone: +91 9876543210

EDUCATION
B.Tech Computer Science

SKILLS
Python, SQL, Machine Learning, Power BI
Communication, Teamwork

PROJECTS
Customer Churn Prediction
Student Management System

CERTIFICATIONS
Python for Data Science

EXPERIENCE
Data Science Intern at ABC Company
Worked with Python and Pandas.
"""

result = analyze_resume(sample_resume)

print("\nRESUME ANALYSIS\n")

for key, value in result.items():
    print(key, ":", value)

print("\nTEST COMPLETED")
