import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import re
from pathlib import Path

# ---------------------------------
# 1. LOAD ORIGINAL DATASET
# ---------------------------------

DATA_PATH = Path("data/raw/Car details v3.csv")
OUTPUT_PATH = Path("data/processed/used_cars_cleaned.csv")

df = pd.read_csv(DATA_PATH)

print("Original dataset shape:", df.shape)


# ---------------------------------
# 2. REMOVE EXACT DUPLICATES
# ---------------------------------

duplicates = df.duplicated().sum()

print("Duplicate records found:", duplicates)

df = df.drop_duplicates().copy()

print("After removing duplicates:", df.shape)


# ---------------------------------
# 3. EXTRACT BRAND AND MODEL
# ---------------------------------

df["brand"] = df["name"].str.strip().str.split().str[0]

df["model"] = (
    df["name"]
    .str.strip()
    .str.split()
    .str[1]
)

print("\nBrands found:")
print(df["brand"].value_counts())


# ---------------------------------
# 4. CONVERT STRING FEATURES
# ---------------------------------

def extract_number(value):

    if pd.isna(value):
        return None

    match = re.search(r"\d+(?:\.\d+)?", str(value).replace(",", ""))

    if match:
        return float(match.group())

    return None


df["mileage_unit"] = df["mileage"].str.extract(
    r"(kmpl|km/kg)", expand=False
)

df["mileage"] = df["mileage"].apply(extract_number)

df["engine"] = df["engine"].apply(extract_number)

df["max_power"] = df["max_power"].apply(extract_number)

df["seats"] = pd.to_numeric(df["seats"], errors="coerce")


# ---------------------------------
# 5. HANDLE MISSING VALUES
# ---------------------------------

numeric_columns = [
    "mileage",
    "engine",
    "max_power",
    "seats"
]

for column in numeric_columns:

    df[column] = df[column].fillna(
        df[column].median()
    )


print(df["brand"].value_counts().head(15))

plt.figure(figsize=(12, 6))

df["brand"].value_counts().head(15).plot(
    kind="bar"
)

plt.title("Top 15 Car Brands")
plt.xlabel("Brand")
plt.ylabel("Number of Cars")
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()

# 4. Price distribution
plt.figure(figsize=(10, 5))

sns.histplot(
    df["selling_price"],
    bins=50,
    kde=True
)

plt.title("Used Car Price Distribution")
plt.xlabel("Selling Price")
plt.tight_layout()
plt.show()

# 5. Numerical feature correlation
numeric_df = df.select_dtypes(
    include=["number"]
).drop(columns=["car_id"], errors="ignore")

plt.figure(figsize=(10, 7))

sns.heatmap(
    numeric_df.corr(),
    annot=True,
    cmap="coolwarm",
    fmt=".2f"
)

plt.title("Feature Correlation")
plt.tight_layout()
plt.show()

# 6. Fuel type distribution
print("\n========== FUEL DISTRIBUTION ==========")

print(df["fuel"].value_counts())

# ---------------------------------
# 6. CREATE UNIQUE RECORD ID
# ---------------------------------

df = df.reset_index(drop=True)

df.insert(
    0,
    "car_id",
    range(1, len(df) + 1)
)


# ---------------------------------
# 7. SAVE CLEANED DATASET
# ---------------------------------

OUTPUT_PATH.parent.mkdir(
    parents=True,
    exist_ok=True
)

df.to_csv(OUTPUT_PATH, index=False)


# ---------------------------------
# 8. FINAL VALIDATION
# ---------------------------------

print("\n========== CLEANING RESULTS ==========")

print("Final shape:", df.shape)

print("\nMissing values:")
print(df.isnull().sum())

print("\nData types:")
print(df.dtypes)

print("\nFirst five cleaned records:")
print(df.head())

print("\nCleaned dataset saved at:", OUTPUT_PATH)
