import pandas as pd
import joblib
import time
from pathlib import Path

from scipy.sparse import load_npz
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import LinearSVC
from sklearn.metrics import accuracy_score


path = Path("data/processed/classification")

X_train = load_npz(path / "X_train.npz")
X_test = load_npz(path / "X_test.npz")

y_train = pd.read_csv(path / "y_train.csv").values.ravel()
y_test = pd.read_csv(path / "y_test.csv").values.ravel()

# models
models = {
    "Logistic Regression": LogisticRegression(max_iter=1000),
    "Decision Tree": DecisionTreeClassifier(max_depth=40, random_state=42),
    "Random Forest": RandomForestClassifier(n_estimators=50, max_depth=30, n_jobs=-1, random_state=42),
    "SVM": LinearSVC(max_iter=2000)
}

output = Path("models/classification")
output.mkdir(parents=True, exist_ok=True)

results = []

# Train and compare
for name, model in models.items():
    start = time.time()

    model.fit(X_train, y_train)
    predictions = model.predict(X_test)

    accuracy = accuracy_score(y_test, predictions)
    duration = round(time.time() - start, 2)

    joblib.dump(model, output / f"{name.lower().replace(' ', '_')}.pkl")

    results.append({"Model": name,"Accuracy": round(accuracy, 4),"Training Time (seconds)": duration})

    print(name, "| Accuracy:", round(accuracy, 4), "| Time:", duration, "seconds")

# Save comparison
pd.DataFrame(results).to_csv(
    "reports/model_evaluation/model_comparison.csv", index=False
)

print("\nMODEL TRAINING COMPLETED!")