import pandas as pd
import re, html, joblib
from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.feature_extraction.text import TfidfVectorizer
from scipy.sparse import save_npz

df = pd.read_csv("data/processed/job_classification_labeled.csv")
df = df[df.job_category != "Other / Unclassified"].copy()

def clean(text):
    text = html.unescape(str(text)).lower()
    text = re.sub(r"<[^>]+>|http\S+", " ", text)
    return re.sub(r"[^a-z0-9+#.\s]", " ", text).strip()

df["text"] = (df.title + " " + df.description).apply(clean)
df = df[df.text.str.len() > 0]

encoder = LabelEncoder()
y = encoder.fit_transform(df.job_category)

X_train, X_test, y_train, y_test = train_test_split(
    df.text, y, test_size=0.2, random_state=42, stratify=y
)

tfidf = TfidfVectorizer(max_features=20000, ngram_range=(1, 2),min_df=3, max_df=0.95)

X_train = tfidf.fit_transform(X_train)
X_test = tfidf.transform(X_test)

data = Path("data/processed/classification")
models = Path("models/classification")
data.mkdir(parents=True, exist_ok=True)
models.mkdir(parents=True, exist_ok=True)

save_npz(data / "X_train.npz", X_train)
save_npz(data / "X_test.npz", X_test)
pd.DataFrame({"label": y_train}).to_csv(data / "y_train.csv", index=False)
pd.DataFrame({"label": y_test}).to_csv(data / "y_test.csv", index=False)

joblib.dump(encoder, models / "label_encoder.pkl")
joblib.dump(tfidf, models / "tfidf_vectorizer.pkl")

print("Training:", X_train.shape)
print("Testing:", X_test.shape)
print("Categories:", len(encoder.classes_))
print("Dataset preparation completed!")
