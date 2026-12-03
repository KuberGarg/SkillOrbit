import os
import pandas as pd

folder = "data/processed"

files = [
    "linkedin_jobs_cleaned.csv",
    "linkedin_jobs_with_skills.csv",
    "role_radar_jobs_cleaned.csv",
    "role_radar_jobs_with_skills.csv"
]

results = []

for file in files:

    path = os.path.join(folder, file)

    if not os.path.exists(path):
        print(f"\nFile not found: {file}")
        continue

    df = pd.read_csv(path, low_memory=False)

    print("\n" + "=" * 50)
    print("Dataset:", file)
    print("Rows and Columns:", df.shape)

    print("\nDuplicate Rows:")
    print(df.duplicated().sum())

    print("\nMissing Values:")
    print(df.isnull().sum()[df.isnull().sum() > 0])

    print("\nColumn Names:")
    print(df.columns.tolist())

    results.append({
        "Dataset": file,
        "Rows": len(df),
        "Columns": len(df.columns),
        "Duplicates": df.duplicated().sum(),
        "Missing Values": df.isnull().sum().sum()
    })

if results:

    os.makedirs("reports/analysis", exist_ok=True)

    report = pd.DataFrame(results)

    report.to_csv(
        "reports/analysis/job_dataset_quality.csv",
        index=False
    )

    print("\nQuality analysis completed!")
    print("Report saved in reports/job_dataset_quality.csv")