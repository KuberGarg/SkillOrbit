
import os
import pandas as pd

BASE_PATH = "data/raw"

all_results = []

for folder, _, files in os.walk(BASE_PATH):

    for file in files:

        if file.lower().endswith(".csv"):

            path = os.path.join(folder, file)

            print(f"\nAnalyzing: {file}")

            try:
               
                chunks = pd.read_csv(
                    path,
                    chunksize=100000,
                    encoding="utf-8"
                )

                total_rows = 0
                missing_values = {}
                columns = []

                for chunk in chunks:

                    if not columns:
                        columns = chunk.columns.tolist()

                    total_rows += len(chunk)

                    null_counts = chunk.isnull().sum()

                    for col, count in null_counts.items():
                        missing_values[col] = (
                            missing_values.get(col, 0) + count
                        )

                print("Total Rows:", total_rows)
                print("Total Columns:", len(columns))

                print("\nMissing Values:")

                for col, count in missing_values.items():

                    if count > 0:
                        percentage = (count / total_rows) * 100

                        print(
                            f"{col}: {count} "
                            f"({percentage:.2f}%)"
                        )

                print("\nCompleted:", file)

                all_results.append({
                    "File": file,
                    "Rows": total_rows,
                    "Columns": len(columns),
                    "Missing_Values": sum(missing_values.values())
                })

            except Exception as e:

                print("Error:", e)



summary = pd.DataFrame(all_results)

os.makedirs("reports", exist_ok=True)

summary.to_csv(
    "reports/dataset_quality_summary.csv",
    index=False
)

print("QUALITY ANALYSIS COMPLETED")

print(summary.to_string(index=False))
print("\nReport saved in reports/dataset_quality_summary.csv")