import os
import json
import pandas as pd

BASE_PATH = "data/raw"
print("SKILLORBIT DATASET ANALYSIS")

# CSV DATASET ANALYSIS
def analyze_csv(file_path):

    print("FILE:", os.path.basename(file_path))

    try:
        df = pd.read_csv(file_path, nrows=5, encoding="utf-8")

        print("\nColumns:")
        print(df.columns.tolist())

        print("\nFirst 5 Records:")
        print(df.head())

        print("\nData Types:")
        print(df.dtypes)

        print("\nSample Shape:")
        print(df.shape)

    except Exception as e:
        print("Error:", e)



# JSON DATASET ANALYSIS
def analyze_json(file_path):

    print("\n" + "=" * 65)
    print("FILE:", os.path.basename(file_path))
    print("=" * 65)

    try:
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        print("\nData Type:", type(data).__name__)

        if isinstance(data, dict):

            print("\nAvailable Keys:")
            print(list(data.keys()))

            print("\nSample:")
            print(str(data)[:1500])

        elif isinstance(data, list):

            print("\nTotal Records:", len(data))

            if data:
                print("\nFirst Record:")
                print(data[0])

    except Exception as e:
        print("Error:", e)

# SCAN ALL DATASET FILES
for folder, subfolders, files in os.walk(BASE_PATH):

    for file in files:

        file_path = os.path.join(folder, file)

        if file.lower().endswith(".csv"):
            analyze_csv(file_path)

        elif file.lower().endswith(".json"):
            analyze_json(file_path)


