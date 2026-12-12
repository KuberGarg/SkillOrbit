# SkillOrbit
### AI-Powered Smart Internship & Job Matching System

SkillOrbit is an AI-powered internship and job recommendation platform designed to help students discover suitable career opportunities based on their skills, education, projects and resume information.

The system combines Machine Learning, Natural Language Processing (NLP) and data analysis to understand job-market trends, classify job roles and recommend relevant opportunities.

---

## 1. Project Objectives

- Analyze real-world job-market trends.
- Extract important information and skills from student resumes.
- Classify job postings into relevant categories.
- Match student resumes with suitable job opportunities.
- Calculate job compatibility scores.
- Identify missing skills.
- Recommend relevant learning opportunities.
- Help students improve their employability.

---

## 2. Technologies Used

| Category | Technologies |
|---|---|
| Programming | Python |
| Frontend | Streamlit |
| Database | MySQL |
| Data Processing | Pandas, NumPy |
| Data Visualization | Matplotlib, Streamlit Charts |
| Machine Learning | Scikit-learn |
| NLP | TF-IDF, Sentence Transformers |
| Resume Processing | PyMuPDF, spaCy |
| Similarity Measurement | Cosine Similarity |
| Development Environment | VS Code, Anaconda |
| Cloud Computing | Google Colab |

### Semantic Matching Model

Planned pretrained model:

`sentence-transformers/all-MiniLM-L6-v2`

---

## 3. Project Structure

```text
SkillOrbit/
│
├── app.py
├── requirements.txt
├── README.md
│
├── pages/
│   ├── 1_Job_Market_Intelligence.py
│   └── 2_Job_Matching.py
│
├── config/
│   └── settings.py
│
├── database/
│   ├── connection.py
│   └── schema.sql
│
├── data/
│   ├── raw/
│   └── processed/
│
├── features/
│   ├── authentication/
│   ├── student_profile/
│   ├── resume/
│   ├── job_market/
│   ├── job_classification/
│   ├── job_matching/
│   ├── recommendations/
│   └── skill_gap/
│
├── models/
│   ├── classification/
│   └── semantic_matching/
│
├── src/
│   ├── data_processing/
│   ├── analysis/
│   │   ├── job_matching.py
│   │   ├── tfidf_job_matching.py
│   │   └── semantic_job_matching.py
│   └── evaluation/
│
├── reports/
│   ├── analysis/
│   ├── figures/
│   └── model_evaluation/
│
├── storage/
│   └── resumes/
│
├── tests/
└── docs/
```

---

## 4. Implemented Features

### A. Student Authentication and Profile

- Student registration and login.
- Student profile management.
- Academic information storage.
- Technical and soft skills management.
- Project and certification information.
- Career preferences.
- MySQL database integration.

### B. Resume Analyzer

- PDF resume upload.
- Resume text extraction.
- Name, email and phone extraction.
- Education extraction.
- Technical skill extraction.
- Soft skill extraction.
- Project and certification extraction.
- Experience extraction.
- Skill standardization using a custom skill dictionary.
- Extracted information storage in MySQL.

### C. Job Market Intelligence

- Job-market data analysis.
- Top job roles.
- Top hiring companies.
- Most demanded technical skills.
- Employment-type distribution.
- Experience-level distribution.
- Location-based job analysis.
- Interactive Streamlit filters.
- Filtered data download.

### D. Machine Learning Job Classification

Trained and evaluated multiple classification algorithms:

- Logistic Regression
- Decision Tree
- Random Forest
- Support Vector Machine (SVM)

**Best-performing model:** Support Vector Machine.

| Model | Accuracy |
|---|---:|
| Logistic Regression | 90.89% |
| Decision Tree | 83.75% |
| Random Forest | 82.82% |
| SVM | 93.08% |

The trained SVM model is saved in:

`models/classification/best_job_classifier.pkl`

### E. TF-IDF Job Matching

Implemented NLP-based job matching using:

- TF-IDF vectorization.
- Resume text processing.
- Job description processing.
- Cosine similarity.
- Job ranking.
- Similarity score calculation.
- CSV result generation.

Output:

`data/processed/tfidf_job_matching_results.csv`

### F. Streamlit Job Matching Dashboard

Implemented:

- Resume selection from the sample resume dataset.
- Personalized recommendation generation for the selected sample resume.
- Job-role filtering.
- Location filtering.
- Minimum similarity score filtering.
- Highest and average match score.
- Job posting links.
- Application links.
- Recommendation download.

---

## 5. Datasets

The project uses real-world LinkedIn job-posting data and resume datasets.

### Main datasets

| Dataset | Description |
|---|---|
| linkedin_jobs_cleaned.csv | Cleaned job postings |
| linkedin_jobs_with_skills.csv | Job postings with extracted skills |
| linkedin_jobs_standardized.csv | Standardized job information and skills |
| resumes_with_skills.csv | Resume dataset with extracted skills |
| resumes_standardized.csv | Standardized resume information |
| resume_job_fit_clean.csv | Resume-job matching dataset |
| student_profiles_clean.csv | Student profile dataset |
| skill_master.csv | Job function categories |

### Dataset size

- LinkedIn job postings: approximately 123,842.
- Resume dataset: 166 records.
- RoleRadar dataset: approximately 2,471 records.

---

## 6. Database

Database: `skillorbit_db`

Main MySQL tables:

- students
- academic_details
- student_skills
- student_projects
- student_certifications
- student_resumes
- career_preferences

Student information and extracted resume skills are stored in MySQL.

---

## 7. Installation and Execution

### Step 1: Clone the repository

```bash
git clone <your-github-repository-url>
```

### Step 2: Open the project

```bash
cd SkillOrbit
```

### Step 3: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure MySQL

Create the database:

```sql
CREATE DATABASE skillorbit_db;
```

Configure your database credentials in the project settings.

### Step 5: Run the application

```bash
streamlit run app.py
```

---

## 8. Development Progress

The project follows a 20-day development plan.

| Day | Task | Status |
|---|---|---|
| Day 1 | Project restructuring | Completed |
| Day 2 | Dataset management | Completed |
| Day 3 | Exploratory Data Analysis | Completed |
| Day 4 | Job Market Intelligence Dashboard | Completed |
| Day 5 | Classification data preparation | Completed |
| Day 6 | ML model training | Completed |
| Day 7 | Model evaluation | Completed |
| Day 8 | Resume parsing | Completed |
| Day 9 | Advanced skill extraction | Completed |
| Day 10 | TF-IDF job matching | Completed |
| Day 11 | Sentence Transformer semantic matching | In Progress |
| Day 12 | Matching evaluation | Pending |
| Day 13 | Hybrid recommendation system | Pending |
| Day 14 | Skill gap analysis | Pending |
| Day 15 | Learning recommendations | Pending |
| Day 16 | Dashboard integration | Pending |
| Day 17 | UI improvements | Pending |
| Day 18 | Database and feature integration | Pending |
| Day 19 | Testing | Pending |
| Day 20 | Documentation and GitHub publication | Pending |

---

## 9. Upcoming Features

### Semantic Job Matching
Use Sentence Transformers to generate resume and job-description embeddings and calculate semantic similarity.

### Hybrid Recommendation System
Combine TF-IDF, semantic similarity and skill-based matching.

### Skill Gap Analysis
Identify missing skills by comparing student skills with job requirements.

### Learning Recommendations
Recommend relevant skills and learning resources to improve employability.

### Career Assistant
Develop an AI-powered career chatbot to help students with career-related questions.

---

## 10. Current Project Limitations

- TF-IDF recommendations currently use sample resumes.
- Semantic matching is under development.
- Student-specific MySQL resume matching is not yet integrated into the recommendation page.
- Skill-gap and learning recommendations are planned for later development.
- TF-IDF similarity scores represent text similarity, not hiring probability.

---

## 11. Project Outcome

SkillOrbit aims to provide an intelligent career-support platform that connects students with relevant internships and job opportunities.

By combining resume analysis, job-market intelligence, Machine Learning and NLP, the system aims to help students understand their strengths, identify skill gaps and make better career decisions.

---

**Project:** SkillOrbit  
**Category:** Data Science | Machine Learning | NLP | AI  
**Interface:** Streamlit  
**Database:** MySQL  
**Development Plan:** 20 Days
```