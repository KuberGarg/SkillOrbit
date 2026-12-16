import pandas as pd
import numpy as np
from pathlib import Path

BASE = Path(__file__).resolve().parents[2]
DATA = BASE / "data" / "processed"

INPUT_FILE = DATA / "manual_relevance_labels.csv"
OUTPUT_FILE = DATA / "matching_evaluation_results.csv"

# Load relevance labels
df = pd.read_csv(INPUT_FILE)

required_columns = {"job_id", "method", "relevance_label"}

if not required_columns.issubset(df.columns):
    raise ValueError(
        f"Missing columns: {required_columns - set(df.columns)}"
    )

df["relevance_label"] = pd.to_numeric(
    df["relevance_label"], errors="raise"
)

# Remove duplicate jobs within each method, preserving ranking order
df = df.drop_duplicates(subset=["method", "job_id"], keep="first")

# Use the highest assigned relevance label for each unique job
relevance = df.groupby("job_id")["relevance_label"].max()

# Relevant-job universe: pooled evaluated candidates
total_relevant = (relevance >= 2).sum()


def calculate_metrics(labels, k):
    top_k = labels[:k]

    # Precision@K
    precision = sum(label >= 2 for label in top_k) / k

    # Recall@K
    recall = (
        sum(label >= 2 for label in top_k) / total_relevant
        if total_relevant else 0
    )

    # NDCG@K using graded relevance
    gains = np.array([2**label - 1 for label in top_k])

    discounts = np.log2(np.arange(2, len(top_k) + 2))

    dcg = np.sum(gains / discounts)

    ideal_labels = sorted(labels, reverse=True)[:k]
    ideal_gains = np.array([2**label - 1 for label in ideal_labels])
    ideal_discounts = np.log2(
        np.arange(2, len(ideal_labels) + 2)
    )

    idcg = np.sum(ideal_gains / ideal_discounts)

    ndcg = dcg / idcg if idcg > 0 else 0

    return precision, recall, ndcg


results = []

for method, group in df.groupby("method"):

    # Preserve the original recommendation ranking
    labels = [
        relevance.loc[job_id]
        for job_id in group["job_id"]
    ]

    p5, r5, n5 = calculate_metrics(labels, 5)
    p10, r10, n10 = calculate_metrics(labels, 10)

    results.append({
        "Method": method,
        "Precision@5": round(p5, 4),
        "Recall@5": round(r5, 4),
        "NDCG@5": round(n5, 4),
        "Precision@10": round(p10, 4),
        "Recall@10": round(r10, 4),
        "NDCG@10": round(n10, 4)
    })

result_df = pd.DataFrame(results)

result_df.to_csv(OUTPUT_FILE, index=False)

print("\nMatching Model Evaluation Results")
print(result_df.to_string(index=False))

print(f"\nTotal unique relevant jobs: {total_relevant}")
print(f"\nSaved: {OUTPUT_FILE}")