
import pandas as pd
from pathlib import Path

BASE = Path(__file__).resolve().parents[2]
DATA = BASE / "data" / "processed"

input_file = DATA / "manual_relevance_candidates.csv"
output_file = DATA / "manual_relevance_labels.csv"

df = pd.read_csv(input_file)

labels = [
    (2, "SQL and Tableau; relevant BI role"),
    (1, "Limited JavaScript overlap"),
    (2, "SQL and data visualization"),
    (1, "Python overlap; primarily software support"),
    (3, "Strong ML, Python and SQL match"),
    (2, "SQL and data analysis"),
    (1, "Deep learning overlap; biology-focused"),
    (1, "Python and SQL overlap; primarily finance"),
    (1, "Python and JavaScript overlap"),
    (1, "Limited Python overlap"),
    (3, "Strong Python, ML, SQL and Power BI match"),
    (3, "Strong analytics, SQL and ML relevance"),
    (3, "Strong data analytics and SQL relevance"),
    (3, "Strong ML, DL and Python match"),
    (2, "Python, SQL and data engineering"),
    (3, "Strong Data Science and ML relevance"),
    (2, "Python, SQL, ML and visualization"),
    (2, "Data Science-oriented description; title mismatch"),
    (2, "Analytics relevance; specialized healthcare requirements"),
    (3, "Strong Python, ML and Data Science match"),
    (3, "Strong ML and DL match"),
    (3, "Python, SQL and predictive modeling"),
    (3, "Strong Python and ML match"),
    (3, "Strong Python, SQL and ML match"),
    (3, "Python, SQL and ML match"),
    (3, "Python, SQL, pandas and visualization"),
    (2, "Python and SQL; limited Data Science focus"),
    (3, "Strong ML and Data Science match"),
    (3, "Strong ML and Data Science match"),
    (2, "Python and some Data Science exposure")
]

if len(df) != len(labels):
    raise ValueError(
        f"Expected {len(labels)} rows but found {len(df)}. "
        "Check the candidate CSV before assigning labels."
    )

df["relevance_label"] = [x[0] for x in labels]
df["reason"] = [x[1] for x in labels]
df["label_source"] = "AI-assisted suggested label"

df.to_csv(output_file, index=False)

print("Relevance labeling completed.")
print("Total records:", len(df))
print("\nLabel distribution:")
print(df["relevance_label"].value_counts().sort_index())
print("\nSaved:", output_file)
