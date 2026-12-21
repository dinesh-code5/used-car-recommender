import numpy as np
import pandas as pd
import joblib
from pathlib import Path

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data/processed/used_cars_cleaned.csv"
MODEL_DIR = ROOT / "models"
MODEL_DIR.mkdir(parents=True, exist_ok=True)

# Feature importance. Euclidean distance adds (weight * difference)^2 per feature,
# so these numbers directly control how much each feature matters.
NUMERIC_WEIGHTS = {
    "selling_price": 2.0,   # most important: stay in the same price range
    "max_power": 1.2,
    "engine": 1.0,
    "year": 1.0,
    "km_driven": 0.8,
    "seats": 0.8,
    "mileage": 0.6,
    "owner_rank": 0.5,
}
CATEGORICAL_WEIGHTS = {
    "fuel": 1.0,
    "transmission": 1.0,
    "brand": 0.3,           # small tie-breaker. Set to 0 to ignore brand completely
}
# NOTE: 'model' is intentionally NOT a feature anymore.

OWNER_RANK = {
    "first owner": 1, "second owner": 2, "third owner": 3,
    "fourth & above owner": 4, "test drive car": 0,
}

df = pd.read_csv(DATA_PATH)
print("Dataset loaded:", df.shape)

feature_df = df.copy()

# owner: text -> ordered number
rank = (feature_df["owner"].astype(str).str.strip().str.lower().map(OWNER_RANK))
feature_df["owner_rank"] = rank.fillna(rank.median() if rank.notna().any() else 1)

# missing values
for col in CATEGORICAL_WEIGHTS:
    feature_df[col] = feature_df[col].fillna("Unknown").astype(str).str.strip()

for col in NUMERIC_WEIGHTS:
    feature_df[col] = pd.to_numeric(feature_df[col], errors="coerce")
    feature_df[col] = feature_df[col].replace([np.inf, -np.inf], np.nan)
    feature_df[col] = feature_df[col].fillna(feature_df[col].median())

# skewed columns -> log
feature_df["selling_price"] = np.log1p(feature_df["selling_price"].clip(lower=0))
feature_df["km_driven"] = np.log1p(feature_df["km_driven"].clip(lower=0))

# one transformer per feature, so each gets its own weight
transformers = (
    [(f"num_{c}", StandardScaler(), [c]) for c in NUMERIC_WEIGHTS]
    + [(f"cat_{c}", OneHotEncoder(handle_unknown="ignore", sparse_output=False), [c])
       for c in CATEGORICAL_WEIGHTS]
)
weights = {f"num_{c}": w for c, w in NUMERIC_WEIGHTS.items()}
weights |= {f"cat_{c}": w for c, w in CATEGORICAL_WEIGHTS.items()}

preprocessor = ColumnTransformer(
    transformers, transformer_weights=weights, sparse_threshold=0  # force dense output
)

X = preprocessor.fit_transform(feature_df).astype(np.float32)
print("Feature matrix shape:", X.shape)

# Save. The "model" is the preprocessor + feature matrix; brute-force distance
# on a few thousand cars needs no NearestNeighbors object.
joblib.dump(preprocessor, MODEL_DIR / "car_preprocessor.joblib")
np.save(MODEL_DIR / "car_features.npy", X)
df.to_csv(MODEL_DIR / "car_metadata.csv", index=False)

# quick sanity test: 5 nearest cars to car #0
dist = np.linalg.norm(X - X[0], axis=1)
nearest = np.argsort(dist)[1:6]
print("\nSelected:", df.iloc[0][["name", "selling_price", "fuel", "transmission"]].to_dict())
for i in nearest:
    r = df.iloc[i]
    print(f"  {r['name']} | Rs {r['selling_price']} | {r['fuel']} | {r['transmission']} | d={dist[i]:.2f}")
print("\nArtifacts saved.")