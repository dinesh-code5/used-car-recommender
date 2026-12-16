
from pathlib import Path

import joblib
import pandas as pd
from scipy.sparse import load_npz


# Project paths
ROOT_DIR = Path(__file__).resolve().parents[1]
MODEL_DIR = ROOT_DIR / "models"

# Load trained artifacts
model = joblib.load(MODEL_DIR / "car_recommender.joblib")
feature_matrix = load_npz(MODEL_DIR / "car_features.npz")
metadata = pd.read_csv(MODEL_DIR / "car_metadata.csv")

# Map car IDs to their corresponding feature-matrix row
car_id_to_index = {
    int(car_id): index
    for index, car_id in enumerate(metadata["car_id"])
}


def get_car(car_id):
    """Return details of a car using its ID."""

    car_id = int(car_id)

    if car_id not in car_id_to_index:
        raise ValueError(f"Car ID {car_id} not found.")

    index = car_id_to_index[car_id]
    return metadata.iloc[index].to_dict()


def get_cars(skip=0, limit=12):
    """Return paginated car inventory."""

    if skip < 0:
        raise ValueError("Skip cannot be negative.")

    if limit < 1 or limit > 100:
        raise ValueError("Limit must be between 1 and 100.")

    total = len(metadata)

    page = metadata.iloc[skip:skip + limit].copy()

    # Replace infinite values with missing values
    page = page.replace([float("inf"), float("-inf")], float("nan"))

    # Convert missing values to JSON-compatible None
    page = page.astype(object).where(pd.notna(page), None)

    cars = page.to_dict(orient="records")

    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "cars": cars
    }


def recommend_cars(car_id, limit=5):
    """
    Find similar cars using cosine similarity.

    Returns a list of recommended cars with similarity scores.
    """

    car_id = int(car_id)

    if car_id not in car_id_to_index:
        raise ValueError(f"Car ID {car_id} not found.")

    if not isinstance(limit, int) or limit < 1:
        raise ValueError("Limit must be a positive integer.")

    selected_index = car_id_to_index[car_id]

    total_cars = feature_matrix.shape[0]
    neighbors_to_fetch = min(limit + 1, total_cars)

    # Find nearest neighbors
    distances, indices = model.kneighbors(
        feature_matrix[selected_index],
        n_neighbors=neighbors_to_fetch
    )

    recommendations = []

    for distance, neighbor_index in zip(
        distances[0], indices[0]
    ):
        # Exclude the selected car itself
        if neighbor_index == selected_index:
            continue

        car = metadata.iloc[neighbor_index].to_dict()

        # Convert cosine distance into similarity
        car["similarity_score"] = round(
            1 - float(distance), 4
        )

        recommendations.append(car)

        if len(recommendations) == limit:
            break

    return recommendations


if __name__ == "__main__":

    test_car_id = 1

    print("\nSELECTED CAR")
    print(get_car(test_car_id))

    print("\nRECOMMENDED CARS")

    results = recommend_cars(test_car_id, limit=5)

    for rank, car in enumerate(results, start=1):
        print(f"\nRecommendation #{rank}")
        print(f"Car ID: {car['car_id']}")
        print(f"Name: {car['name']}")
        print(f"Price: ₹{car['selling_price']}")
        print(f"Similarity: {car['similarity_score']}")
