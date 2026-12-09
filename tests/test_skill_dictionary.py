import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from features.resume.skill_dictionary import validate_resume_skills

technical = ["Python", "ML", "SQL", "Unknown Tool"]
soft = ["Communication", "Teamwork"]

result = validate_resume_skills(technical, soft)

print(result)
