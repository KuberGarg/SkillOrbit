import pandas as pd
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

BASE = Path(__file__).resolve().parents[2]
DATA = BASE / "data" / "processed"


def run_matching(resume_index=0):

    resumes = pd.read_csv(DATA / "resumes_standardized.csv")
    jobs = pd.read_csv(DATA / "linkedin_jobs_standardized.csv")

    resume_text = str(resumes.iloc[resume_index]["Resume"])

    jobs["description"] = jobs["description"].fillna("").astype(str)

    valid_jobs = jobs[jobs["description"].str.strip() != ""].copy()

    vectorizer = TfidfVectorizer(
        stop_words="english",
        max_features=50000,
        ngram_range=(1, 2),
        min_df=2
    )

    job_vectors = vectorizer.fit_transform(valid_jobs["description"])

    resume_vector = vectorizer.transform([resume_text])

    similarity_scores = cosine_similarity(
        resume_vector,
        job_vectors
    ).flatten()

    valid_jobs["tfidf_score"] = similarity_scores * 100

    results = valid_jobs[
        [
            "job_id",
            "company_name",
            "title",
            "location",
            "job_posting_url",
            "application_url",
            "tfidf_score"
        ]
    ].copy()

    results = results.sort_values(
        by="tfidf_score",
        ascending=False
    )

    results["tfidf_score"] = results["tfidf_score"].round(2)

    results.to_csv(
        DATA / "tfidf_job_matching_results.csv",
        index=False
    )

    print("\nTop 10 TF-IDF Job Recommendations:\n")
    print(results.head(10).to_string(index=False))


if __name__ == "__main__":
    run_matching()
