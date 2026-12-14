import pandas as pd
import numpy as np
import sys

from pathlib import Path
from sklearn.metrics.pairwise import cosine_similarity
from scipy.stats import spearmanr

sys.path.append(str(Path(__file__).resolve().parents[2]))

from src.analysis.tfidf_job_matching import run_matching

BASE = Path(__file__).resolve().parents[2]
DATA = BASE / "data" / "processed"


def run_semantic_matching(resume_index=0):

    resumes = pd.read_csv(DATA / "resumes_standardized.csv")
    jobs = pd.read_csv(DATA / "linkedin_jobs_standardized.csv")

    resume_embeddings = np.load(DATA / "resume_embeddings.npy")
    job_embeddings = np.load(DATA / "job_embeddings.npy")

    if resume_index < 0 or resume_index >= len(resume_embeddings):
        raise IndexError("Invalid resume index")

    if len(jobs) != len(job_embeddings):
        raise ValueError("Job dataset and embeddings have different row counts")

    resume_vector = resume_embeddings[resume_index].reshape(1, -1)

    scores = cosine_similarity(
        resume_vector,
        job_embeddings
    ).flatten()

    jobs["semantic_score"] = scores * 100

    results = jobs[
        [
            "job_id",
            "company_name",
            "title",
            "location",
            "job_posting_url",
            "application_url",
            "semantic_score"
        ]
    ].copy()

    results = results.sort_values(
        "semantic_score",
        ascending=False
    )

    results["semantic_score"] = results["semantic_score"].round(2)

    return results.reset_index(drop=True)


def compare_matching_models(resume_index=0):

    print("\nGenerating TF-IDF recommendations...")

    tfidf = run_matching(resume_index)

    print("\nGenerating Semantic recommendations...")

    semantic = run_semantic_matching(resume_index)

    comparison = tfidf.merge(
        semantic,
        on="job_id",
        suffixes=("_tfidf", "_semantic")
    )

    comparison["tfidf_rank"] = comparison["tfidf_score"].rank(
        ascending=False,
        method="min"
    )

    comparison["semantic_rank"] = comparison["semantic_score"].rank(
        ascending=False,
        method="min"
    )

    correlation, _ = spearmanr(
        comparison["tfidf_rank"],
        comparison["semantic_rank"]
    )

    tfidf_top10 = set(tfidf.head(10)["job_id"])

    semantic_top10 = set(semantic.head(10)["job_id"])

    common_jobs = tfidf_top10.intersection(semantic_top10)

    print("\n========== TF-IDF TOP 10 ==========")

    print(
        tfidf.head(10)[
            ["job_id", "title", "tfidf_score"]
        ].to_string(index=False)
    )

    print("\n========== SEMANTIC TOP 10 ==========")

    print(
        semantic.head(10)[
            ["job_id", "title", "semantic_score"]
        ].to_string(index=False)
    )

    print("\n========== MODEL COMPARISON ==========")

    print("Common jobs in Top 10:", len(common_jobs))

    print(
        "Spearman Rank Correlation:",
        round(correlation, 4) if pd.notna(correlation) else "Not available"
    )

    print("\nCommon Job IDs:")

    for job_id in common_jobs:
        print(job_id)

    return comparison


if __name__ == "__main__":

    results = run_semantic_matching(resume_index=0)

    results.to_csv(
        DATA / "semantic_job_matching_results.csv",
        index=False
    )

    print("\nTop 10 Semantic Job Recommendations:")

    print(results.head(10).to_string(index=False))

    compare_matching_models(resume_index=0)