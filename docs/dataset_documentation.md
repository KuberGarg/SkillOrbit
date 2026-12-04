# SkillOrbit – Dataset Documentation

## 1. Job Market Dataset

### linkedin_jobs_with_skills.csv
- Rows: 123,842
- Columns: 16
- Purpose: Job market analysis, skill demand and recommendations.
- Important fields:
  - job_id
  - title
  - company_name
  - location
  - description
  - formatted_work_type
  - formatted_experience_level
  - required_skills
  - extracted_skills
  - all_skills
- Issues:
  - Missing salary information.
  - Missing experience levels in some records.
  - Some missing extracted skills.

### linkedin_jobs_standardized.csv
- Rows: 123,842
- Columns: 17
- Purpose: ML classification and standardized skill analysis.
- Important field: standardized_skills.

## 2. Resume Dataset

### resumes_with_skills.csv
- Rows: 166
- Columns: 3
- Purpose: Resume analysis and skill extraction.
- Fields:
  - Category
  - Resume
  - extracted_skills

## 3. Resume-Job Matching Dataset

### resume_job_fit_clean.csv
- Rows: 2,385
- Columns: 10
- Purpose: Initial resume-job matching experiments.
- Important fields:
  - resume_text
  - job_text
  - job_required_skills
  - resume_skill_list
  - ai_matched_skills
  - ai_match_score
- Note: Existing score generation method requires verification.

## 4. Student Profile Dataset

### student_profiles_clean.csv
- Rows: 640
- Columns: 8
- Purpose: Student-job recommendation experiments.
- Important fields:
  - skills
  - experience_years
  - seniority
  - preferred_domains
  - preferred_locations
  - career_intent
- Issue: preferred_role is completely missing.

## 5. Skill Reference Dataset

### skill_master.csv
- Rows: 35
- Columns: 2
- Purpose: Additional skill reference.
- Fields:
  - skill_abr
  - skill_name
- Note: This is not a complete technical skill dictionary.

## 6. Role Radar Datasets

### phase2_pairs.json
- Records: 5,000
- Unique pair IDs: 5,000
- Duplicate IDs: 0

### phase2_labels.json
- Records: 4,945
- Matching labels: 4,945
- Missing labels: 55

### phase3_pairs.json
- Records: 5,000
- Unique pair IDs: 5,000
- Duplicate IDs: 0

### phase3_labels.json
- Records: 22,465
- Matching labels: 4,975
- Unmatched labels: 17,490
- Use only records matching phase3_pairs.json.

### gold_labels.json
- Records: 108
- Unique IDs: 108
- Purpose: Potential evaluation reference.
- Note: Review labels before treating them as ground truth.

## 7. Data Quality Summary

- Duplicate rows: 0 in the inspected processed datasets.
- Missing values exist in selected datasets.
- Role Radar labels require pair-ID-based joining.
- Original raw datasets must remain unchanged.

## 8. Dataset Usage Principles

1. Keep raw datasets unchanged.
2. Use processed datasets for experiments.
3. Join Role Radar pairs and labels using pair_id.
4. Never treat unverified scores as ground truth.
5. Document preprocessing and model evaluation.