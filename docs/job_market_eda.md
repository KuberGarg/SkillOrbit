# SkillOrbit – Job Market Exploratory Data Analysis (EDA)

## 1. Introduction

Exploratory Data Analysis (EDA) is performed to understand job-market trends using real-world job posting data.

The purpose of this analysis is to identify:
- Popular job roles.
- Leading hiring companies.
- Popular job locations.
- Employment type distribution.
- Required experience levels.
- In-demand technical skills.

These insights will help SkillOrbit recommend suitable jobs and identify skill gaps for students.

## 2. Dataset Overview

**Dataset:** `linkedin_jobs_with_skills.csv`

**Location:** `data/processed/`

| Metric | Value |
|---|---:|
| Total job postings | 123,842 |
| Unique job titles | 71,531 |
| Unique companies | 24,417 |
| Unique locations | 8,526 |
| Duplicate rows | 0 |

The dataset contains job titles, company names, locations, employment types, experience levels and extracted skills.

## 3. Top 15 Job Roles

The most frequently occurring job titles were identified.

| Job Role | Postings |
|---|---:|
| Sales Manager | 673 |
| Customer Service Representative | 482 |
| Project Manager | 360 |
| Assistant Store Manager | 320 |
| Administrative Assistant | 261 |
| Senior Accountant | 244 |
| Salesperson | 241 |
| Executive Assistant | 232 |
| Registered Nurse | 216 |
| Receptionist | 205 |
| Staff Accountant | 204 |
| Account Executive | 197 |
| Retail Sales Associate | 190 |
| Sales Associate | 190 |
| Store Manager | 186 |

**Finding:** Sales, retail, administration, accounting and healthcare roles appear frequently.

The dataset contains 71,531 unique job titles, indicating substantial job-title diversity.

## 4. Top 15 Hiring Companies

| Company | Job Postings |
|---|---:|
| Liberty Healthcare and Rehabilitation Services | 1,108 |
| The Job Network | 1,003 |
| J. Galt | 604 |
| TEKsystems | 529 |
| Lowe's Companies, Inc. | 527 |
| Ingersoll Rand | 517 |
| Capital One | 496 |
| Cogent Communications | 476 |
| Insight Global | 418 |
| Dice | 415 |
| Wells Fargo | 388 |
| Circle K | 381 |
| Amazon | 343 |
| Macy's | 333 |
| Millennium Recruiting, Inc. | 329 |

**Finding:** Liberty Healthcare and Rehabilitation Services has the highest number of postings in this dataset.

Some listed organizations may be staffing agencies or recruitment platforms rather than direct employers.

## 5. Popular Job Locations

| Location | Job Postings |
|---|---:|
| United States | 8,122 |
| New York, NY | 2,755 |
| Chicago, IL | 1,834 |
| Houston, TX | 1,762 |
| Dallas, TX | 1,383 |
| Atlanta, GA | 1,363 |
| Boston, MA | 1,176 |
| Austin, TX | 1,083 |
| Charlotte, NC | 1,075 |
| Phoenix, AZ | 1,059 |
| Washington, DC | 985 |
| Los Angeles, CA | 972 |
| San Francisco, CA | 884 |
| New York City Metropolitan Area | 837 |
| Seattle, WA | 818 |

**Finding:** New York, Chicago, Houston and Dallas are among the prominent individual city locations.

The dataset contains both country-level and city-level location records.

## 6. Employment Type Distribution

| Employment Type | Postings | Percentage |
|---|---:|---:|
| Full-time | 98,807 | 79.78% |
| Contract | 12,117 | 9.78% |
| Part-time | 9,696 | 7.83% |
| Temporary | 1,190 | 0.96% |
| Internship | 983 | 0.79% |
| Volunteer | 562 | 0.45% |
| Other | 487 | 0.39% |

**Finding:** Full-time employment dominates the dataset, accounting for approximately 80% of the postings.

Internship opportunities represent a relatively small share.

## 7. Experience Level Distribution

| Experience Level | Postings | Percentage |
|---|---:|---:|
| Mid-Senior level | 41,489 | 43.93% |
| Entry level | 36,708 | 38.87% |
| Associate | 9,826 | 10.40% |
| Director | 3,746 | 3.97% |
| Internship | 1,449 | 1.53% |
| Executive | 1,222 | 1.29% |

**Dataset quality:**

| Metric | Value |
|---|---:|
| Total postings | 123,842 |
| Valid experience-level records | 94,440 |
| Missing experience levels | 29,402 |
| Missing percentage | 23.74% |

Percentages are calculated using only valid experience-level records.

**Finding:** Mid-Senior and Entry-level positions together account for approximately 82.8% of postings with known experience levels.

## 8. Demanded Technical Skills

Skills were extracted from the `extracted_skills` column.

The analysis:
- Split comma-separated skills.
- Normalized skill names.
- Removed missing values.
- Excluded communication, leadership and problem solving.
- Counted each skill only once per job posting.

### Top 20 Technical Skills

| Technical Skill | Job Postings | Percentage |
|---|---:|---:|
| Excel | 18,107 | 14.62% |
| SQL | 5,183 | 4.19% |
| Python | 4,648 | 3.75% |
| AWS | 3,161 | 2.55% |
| Azure | 2,918 | 2.36% |
| Java | 2,664 | 2.15% |
| JavaScript | 1,962 | 1.58% |
| HTML | 1,772 | 1.43% |
| Machine Learning | 1,710 | 1.38% |
| Linux | 1,701 | 1.37% |
| React | 1,420 | 1.15% |
| Data Science | 1,322 | 1.07% |
| C++ | 1,294 | 1.04% |
| Tableau | 1,245 | 1.01% |
| Git | 1,206 | 0.97% |
| Kubernetes | 1,168 | 0.94% |
| Power BI | 1,069 | 0.86% |
| Docker | 1,058 | 0.85% |
| CSS | 1,003 | 0.81% |
| GitHub | 528 | 0.43% |

**Finding:**
- Excel is the most frequently identified skill.
- SQL and Python are prominent data-related skills.
- AWS and Azure are important cloud technologies.
- Machine Learning and Data Science also appear among the top skills.

Percentages represent the proportion of all 123,842 job postings containing each skill. Skills can overlap, so percentages do not add up to 100%.

## 9. Key Findings

1. The dataset contains 123,842 job postings.
2. Sales, retail, administration and accounting roles appear frequently.
3. Liberty Healthcare and Rehabilitation Services has the most postings among the listed companies.
4. New York, Chicago and Houston are prominent job locations.
5. Full-time employment represents 79.78% of postings.
6. Mid-Senior and Entry-level positions dominate the records with known experience levels.
7. Excel, SQL and Python are among the most frequently identified technical skills.
8. Cloud technologies such as AWS and Azure also appear in the top 20.

## 10. Dataset Limitations

- Approximately 23.74% of experience-level values are missing.
- Company names are missing for some postings.
- Location values mix country-level, city-level and metropolitan-area records.
- Extracted skills depend on the skill extraction process and may not capture every skill in a job description.
- The skill analysis excludes three identified soft skills, but the remaining results may still contain non-technical skills.
- Job posting counts do not necessarily represent unique vacancies across different platforms or employers.
- The dataset's job-market distribution should not be assumed to represent every country equally.

## 11. Conclusion

The EDA provides a useful overview of job-market trends, including popular roles, companies, locations, employment types, experience requirements and demanded skills.

These findings will support the next development stages of SkillOrbit:

- Job-role classification using Machine Learning.
- Resume skill extraction using NLP.
- Semantic resume-job matching.
- Personalized job recommendations.
- Skill-gap analysis and learning recommendations.

## 12. Generated Reports and Charts

### CSV Reports

Stored in `reports/analysis/`:

- `top_job_roles.csv`
- `top_hiring_companies.csv`
- `top_job_locations.csv`
- `employment_type_distribution.csv`
- `experience_level_distribution.csv`
- `top_demanded_skills.csv`
- `top_technical_skills.csv`

### Charts

Stored in `reports/figures/`:

- `top_job_roles.png`
- `top_hiring_companies.png`
- `top_job_locations.png`
- `employment_type_distribution.png`
- `experience_level_distribution.png`
- `top_demanded_skills.png`
- `top_technical_skills.png`