
import pandas as pd
import numpy as np
import joblib

from pathlib import Path
from scipy.sparse import save_npz

from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.neighbors import NearestNeighbors


ROOT = Path(__file__).resolve().parents[1]

DATA_PATH = ROOT / "data/processed/used_cars_cleaned.csv"
MODEL_DIR = ROOT / "models"

MODEL_DIR.mkdir(parents=True, exist_ok=True)


# ==========================================
# 2. LOAD DATA
# ==========================================

df = pd.read_csv(DATA_PATH)

print("Dataset loaded:", df.shape)


# ==========================================
# 3. SELECT FEATURES
# ==========================================

categorical_features = [
    "brand",
    "model",
    "fuel",
    "transmission",
    "owner"
]

numeric_features = [
    "selling_price",
    "year",
    "km_driven",
    "mileage",
    "engine",
    "max_power",
    "seats"
]

feature_df = df[
    categorical_features + numeric_features
].copy()


# ==========================================
# 4. HANDLE MISSING VALUES
# ==========================================

for col in categorical_features:

    feature_df[col] = (
        feature_df[col]
        .fillna("Unknown")
        .astype(str)
        .str.strip()
    )

for col in numeric_features:

    feature_df[col] = pd.to_numeric(
        feature_df[col],
        errors="coerce"
    )

    feature_df[col] = feature_df[col].replace(
        [np.inf, -np.inf],
        np.nan
    )

    feature_df[col] = feature_df[col].fillna(
        feature_df[col].median()
    )


# ==========================================
# 5. LOG TRANSFORMATION
# ==========================================

feature_df["selling_price"] = np.log1p(
    feature_df["selling_price"].clip(lower=0)
)

feature_df["km_driven"] = np.log1p(
    feature_df["km_driven"].clip(lower=0)
)


# ==========================================
# 6. CREATE PREPROCESSOR
# ==========================================

preprocessor = ColumnTransformer(

    transformers=[

        (
            "identity",
            OneHotEncoder(handle_unknown="ignore"),
            ["brand", "model"]
        ),

        (
            "preferences",
            OneHotEncoder(handle_unknown="ignore"),
            ["fuel", "transmission", "owner"]
        ),

        (
            "price",
            StandardScaler(),
            ["selling_price"]
        ),

        (
            "usage",
            StandardScaler(),
            ["year", "km_driven", "mileage"]
        ),

        (
            "specifications",
            StandardScaler(),
            ["engine", "max_power", "seats"]
        )

    ],

    transformer_weights={

        "identity": 1.5,
        "preferences": 1.4,
        "price": 1.7,
        "usage": 1.0,
        "specifications": 0.8

    }
)


# ==========================================
# 7. TRANSFORM DATA
# ==========================================

print("\nTransforming features...")

feature_matrix = preprocessor.fit_transform(
    feature_df
)

print("Feature matrix shape:", feature_matrix.shape)


# ==========================================
# 8. BUILD RECOMMENDATION MODEL
# ==========================================

print("\nBuilding Nearest Neighbors model...")

model = NearestNeighbors(
    metric="cosine",
    algorithm="brute",
    n_jobs=-1
)

model.fit(feature_matrix)

print("Model fitted successfully!")


# ==========================================
# 9. SAVE MODEL
# ==========================================

joblib.dump(
    preprocessor,
    MODEL_DIR / "car_preprocessor.joblib"
)

joblib.dump(
    model,
    MODEL_DIR / "car_recommender.joblib"
)

save_npz(
    MODEL_DIR / "car_features.npz",
    feature_matrix
)

df.to_csv(
    MODEL_DIR / "car_metadata.csv",
    index=False
)


# ==========================================
# 10. TEST MODEL
# ==========================================

distances, indices = model.kneighbors(
    feature_matrix[0],
    n_neighbors=6
)

print("\n========== TEST RECOMMENDATIONS ==========")

print("\nSelected car:")

print(
    df.iloc[0][
        ["car_id", "name", "selling_price"]
    ]
)

print("\nSimilar cars:")

for distance, index in zip(
    distances[0][1:],
    indices[0][1:]
):

    car = df.iloc[index]

    similarity = 1 - distance

    print("\nCar ID:", car["car_id"])
    print("Name:", car["name"])
    print("Price:", car["selling_price"])
    print("Similarity:", round(similarity, 4))


# ==========================================
# 11. FINAL SUMMARY
# ==========================================

print("\n========== TRAINING SUMMARY ==========")

print("Total cars:", len(df))
print("Features:", feature_matrix.shape[1])
print("Algorithm: Nearest Neighbors")
print("Metric: Cosine Similarity")

print("\nModel artifacts saved successfully!")
