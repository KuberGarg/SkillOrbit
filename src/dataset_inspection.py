import os

# Main dataset directory
DATA_PATH = "data/raw"


extensions = [".csv", ".json", ".xlsx", ".xls", ".txt", ".pdf"]

print("SKILLORBIT DATASET INSPECTION")


total_files = 0

for folder, subfolders, files in os.walk(DATA_PATH):

    for file in files:

        if any(file.lower().endswith(ext) for ext in extensions):

            file_path = os.path.join(folder, file)
            size = os.path.getsize(file_path) / (1024 * 1024)

            print(f"\nFile Name : {file}")
            print(f"Location  : {file_path}")
            print(f"Size      : {size:.2f} MB")

            total_files += 1


print("Total Files:", total_files)

