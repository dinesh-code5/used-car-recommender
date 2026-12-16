
import pandas as pd
from pathlib import Path

# Dataset location
DATA_PATH = Path("data/raw/Car details v3.csv")

# Check whether file exists
if not DATA_PATH.exists():
    print("Dataset not found!")
    print("Available CSV files:")

    for file in Path("data/raw").glob("*.csv"):
        print(file)

    raise FileNotFoundError("Check your dataset filename.")

# Load dataset
df = pd.read_csv(DATA_PATH)

# Basic information
print("\n--- DATASET SHAPE ---")
print(df.shape)

print("\n--- FIRST 5 RECORDS ---")
print(df.head())

print("\n--- COLUMN NAMES ---")
print(df.columns.tolist())

print("\n--- DATA TYPES ---")
print(df.dtypes)

print("\n--- MISSING VALUES ---")
print(df.isnull().sum())

print("\n--- DUPLICATE RECORDS ---")
print(df.duplicated().sum())

print("\n--- STATISTICAL SUMMARY ---")
print(df.describe(include="all"))

print("\n--- DATASET INFORMATION ---")
df.info()
