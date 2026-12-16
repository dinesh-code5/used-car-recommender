
import pandas as pd
import numpy as np

from sklearn.preprocessing import (
    StandardScaler,
    OneHotEncoder
)

from sklearn.compose import ColumnTransformer


# ==========================================
# 1. LOAD CLEANED DATASET
# ==========================================

df = pd.read_csv(
    "data/processed/used_cars_cleaned.csv"
)

print("Dataset loaded:", df.shape)


# ==========================================
# 2. SELECT RECOMMENDATION FEATURES
# ==========================================

categorical_features = [
    "brand",
    "model",
    "fuel",
    "transmission",
    "owner",
    "mileage_unit"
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
# 3. HANDLE CATEGORICAL MISSING VALUES
# ==========================================

for col in categorical_features:

    feature_df[col] = (
        feature_df[col]
        .fillna("Unknown")
        .astype(str)
        .str.strip()
    )


# ==========================================
# 4. HANDLE NUMERICAL VALUES
# ==========================================

for col in numeric_features:

    feature_df[col] = pd.to_numeric(
        feature_df[col],
        errors="coerce"
    )

    feature_df[col] = feature_df[col].fillna(
        feature_df[col].median()
    )


# ==========================================
# 5. LOG TRANSFORMATION
# ==========================================

# Price and kilometres driven can have
# highly skewed distributions.

feature_df["selling_price"] = np.log1p(
    feature_df["selling_price"].clip(lower=0)
)

feature_df["km_driven"] = np.log1p(
    feature_df["km_driven"].clip(lower=0)
)


# ==========================================
# 6. FEATURE GROUPS
# ==========================================

identity_features = ["brand", "model"]

preference_features = [
    "fuel",
    "transmission",
    "owner",
    "mileage_unit"
]

price_features = ["selling_price"]

usage_features = [
    "year",
    "km_driven",
    "mileage"
]

specification_features = [
    "engine",
    "max_power",
    "seats"
]


# ==========================================
# 7. BUILD PREPROCESSING PIPELINE
# ==========================================

preprocessor = ColumnTransformer(

    transformers=[

        (
            "identity",
            OneHotEncoder(handle_unknown="ignore"),
            identity_features
        ),

        (
            "preferences",
            OneHotEncoder(handle_unknown="ignore"),
            preference_features
        ),

        (
            "price",
            StandardScaler(),
            price_features
        ),

        (
            "usage",
            StandardScaler(),
            usage_features
        ),

        (
            "specifications",
            StandardScaler(),
            specification_features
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
# 8. TRANSFORM DATA
# ==========================================

feature_matrix = preprocessor.fit_transform(
    feature_df
)


# ==========================================
# 9. VALIDATE RESULTS
# ==========================================

print("\n========== FEATURE ENGINEERING ==========")

print("Original records:", len(df))

print(
    "Feature matrix shape:",
    feature_matrix.shape
)

print(
    "Feature matrix type:",
    type(feature_matrix)
)

print(
    "Total missing values:",
    feature_df.isnull().sum().sum()
)

print("\nFeature engineering completed.")
