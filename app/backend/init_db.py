from .data_loader import load_internship_dataset

csv_path = "data/internships.csv"

count = load_internship_dataset(csv_path)

print(f"Loaded {count} internships into vector DB")
