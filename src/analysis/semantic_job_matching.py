import pandas as pd
import numpy as np
import torch

from pathlib import Path
from sentence_transformers import SentenceTransformer

BASE = Path(__file__).resolve().parents[2]
DATA = BASE / "data" / "processed"

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


def generate_embeddings():

    print("Loading datasets...")

    resumes = pd.read_csv(DATA / "resumes_standardized.csv")
    jobs = pd.read_csv(DATA / "linkedin_jobs_standardized.csv")

    resume_texts = resumes["Resume"].fillna("").astype(str).tolist()
    job_texts = jobs["description"].fillna("").astype(str).tolist()

    device = "cuda" if torch.cuda.is_available() else "cpu"

    print("Device:", device)
    print("Loading model...")

    model = SentenceTransformer(MODEL_NAME, device=device)

    print("Generating resume embeddings...")

    resume_embeddings = model.encode(
        resume_texts,
        batch_size=32,
        show_progress_bar=True,
        convert_to_numpy=True
    )

    print("Generating job embeddings...")

    job_embeddings = model.encode(
        job_texts,
        batch_size=64,
        show_progress_bar=True,
        convert_to_numpy=True
    )

    np.save(DATA / "resume_embeddings.npy", resume_embeddings)
    np.save(DATA / "job_embeddings.npy", job_embeddings)

    print("\nEmbedding generation completed!")
    print("Resume embeddings:", resume_embeddings.shape)
    print("Job embeddings:", job_embeddings.shape)


if __name__ == "__main__":
    generate_embeddings()