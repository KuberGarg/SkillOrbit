import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE_DIR))

from features.resume.resume_service import extract_text
from features.resume.resume_analyzer import analyze_resume

# resume path
RESUME_PATH = BASE_DIR / "tests" / "sample_resumes" / "sample_resume.pdf"

if not RESUME_PATH.exists():
    print("Resume file not found!")
    exit()

# Extract text from PDF
text = extract_text(RESUME_PATH)

if not text:
    print("No readable text found!")
    exit()

print("\nRESUME TEXT EXTRACTION SUCCESSFUL")


result = analyze_resume(text)

print("\nRESUME ANALYSIS ")

for key, value in result.items():
    print(f"\n{key.replace('_', ' ').title()}:")
    print(value)

