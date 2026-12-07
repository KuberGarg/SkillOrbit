import pandas as pd
import joblib
import matplotlib.pyplot as plt
from pathlib import Path

from scipy.sparse import load_npz
from sklearn.metrics import (accuracy_score, precision_score, recall_score,f1_score, classification_report, confusion_matrix,
    ConfusionMatrixDisplay)
from sklearn.model_selection import StratifiedKFold, cross_val_score

# Load test data
data = Path("data/processed/classification")
models_path = Path("models/classification")
report_path = Path("reports/model_evaluation")
report_path.mkdir(parents=True, exist_ok=True)

X_train = load_npz(data / "X_train.npz")
X_test = load_npz(data / "X_test.npz")
y_train = pd.read_csv(data / "y_train.csv").values.ravel()
y_test = pd.read_csv(data / "y_test.csv").values.ravel()

encoder = joblib.load(models_path / "label_encoder.pkl")
names = encoder.classes_

models = {
    "Logistic Regression": "logistic_regression.pkl",
    "Decision Tree": "decision_tree.pkl",
    "Random Forest": "random_forest.pkl",
    "SVM": "svm.pkl"
}

results = []
loaded_models = {}

# Evaluate all models
for name, file in models.items():
    model = joblib.load(models_path / file)
    loaded_models[name] = model

    pred = model.predict(X_test)

    results.append({
        "Model": name,
        "Accuracy": accuracy_score(y_test, pred),
        "Precision": precision_score(y_test, pred, average="weighted"),
        "Recall": recall_score(y_test, pred, average="weighted"),
        "F1 Score": f1_score(y_test, pred, average="weighted")
    })

    pd.DataFrame(classification_report(
        y_test, pred, target_names=names, output_dict=True
    )).transpose().to_csv(report_path / f"{name.lower().replace(' ', '_')}_report.csv")

# Cross-validation for top two candidates
candidates = ["SVM", "Logistic Regression"]
cv = StratifiedKFold(n_splits=3, shuffle=True, random_state=42)

for name in candidates:
    scores = cross_val_score(
        loaded_models[name], X_train, y_train,
        cv=cv, scoring="f1_macro", n_jobs=-1
    )
    print(name, "CV Macro F1:", scores.mean().round(4))

results = pd.DataFrame(results)
results.to_csv(report_path / "evaluation_comparison.csv", index=False)

print("\nMODEL EVALUATION")
print(results.round(4).to_string(index=False))

# Select best model by weighted F1
best_name = results.loc[results["F1 Score"].idxmax(), "Model"]
best_model = loaded_models[best_name]

joblib.dump(best_model, models_path / "best_job_classifier.pkl")

# Confusion matrix
pred = best_model.predict(X_test)
cm = confusion_matrix(y_test, pred)

pd.DataFrame(cm, index=names, columns=names).to_csv(
    report_path / "confusion_matrix.csv"
)

fig, ax = plt.subplots(figsize=(14, 14))
display = ConfusionMatrixDisplay(cm, display_labels=names)
display.plot(xticks_rotation=90, cmap="Blues", ax=ax)
plt.tight_layout()
plt.savefig(report_path / "confusion_matrix.png", dpi=300)
plt.close()

print("\nBEST MODEL:", best_name)
print("Saved: models/classification/best_job_classifier.pkl")
print("Evaluation completed!")
