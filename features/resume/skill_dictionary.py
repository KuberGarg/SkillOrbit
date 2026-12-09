# Technical skills with standardized names
TECHNICAL_SKILLS = {
    "python": "Python", "java": "Java", "c++": "C++",
    "sql": "SQL", "mysql": "MySQL", "postgresql": "PostgreSQL",
    "mongodb": "MongoDB", "html": "HTML", "css": "CSS",
    "javascript": "JavaScript", "react": "React",
    "node.js": "Node.js", "flask": "Flask", "django": "Django",
    "machine learning": "Machine Learning",
    "deep learning": "Deep Learning", "data science": "Data Science",
    "data analysis": "Data Analysis", "pandas": "Pandas",
    "numpy": "NumPy", "scikit-learn": "Scikit-learn",
    "tensorflow": "TensorFlow", "pytorch": "PyTorch",
    "power bi": "Power BI", "tableau": "Tableau", "excel": "Excel",
    "aws": "AWS", "azure": "Azure", "docker": "Docker",
    "kubernetes": "Kubernetes", "linux": "Linux", "git": "Git",
    "github": "GitHub", "nlp": "NLP",
    "computer vision": "Computer Vision", "statistics": "Statistics"
}

# Soft skills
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

# Alternative names
SKILL_ALIASES = {
    "ml": "Machine Learning",
    "js": "JavaScript",
    "react.js": "React",
    "reactjs": "React",
    "nodejs": "Node.js",
    "sklearn": "Scikit-learn",
    "powerbi": "Power BI",
    "py": "Python"
}


def match_skills(skills, skill_dictionary):
    recognized = set()
    unrecognized = set()

    valid_skills = set(skill_dictionary.values())

    for skill in skills:
        name = str(skill).strip()

        if not name:
            continue

        name = SKILL_ALIASES.get(name.lower(), name)
        name = skill_dictionary.get(name.lower(), name)

        if name in valid_skills:
            recognized.add(name)
        else:
            unrecognized.add(name)

    return sorted(recognized), sorted(unrecognized)


def validate_resume_skills(technical, soft):
    tech_found, tech_unknown = match_skills(
        technical, TECHNICAL_SKILLS
    )

    soft_found, soft_unknown = match_skills(
        soft, SOFT_SKILLS
    )

    return {
        "technical_skills": tech_found,
        "soft_skills": soft_found,
        "unrecognized_technical_skills": tech_unknown,
        "unrecognized_soft_skills": soft_unknown
    }
