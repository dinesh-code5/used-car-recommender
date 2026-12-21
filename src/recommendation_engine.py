from pathlib import Path

import numpy as np
import pandas as pd

ROOT_DIR = Path(__file__).resolve().parents[1]
MODEL_DIR = ROOT_DIR / "models"

feature_matrix = np.load(MODEL_DIR / "car_features.npy")
metadata = pd.read_csv(MODEL_DIR / "car_metadata.csv")

car_id_to_index = {int(cid): i for i, cid in enumerate(metadata["car_id"])}
prices = metadata["selling_price"].to_numpy(dtype=float)
models = metadata["model"].astype(str).to_numpy()

# Try a tight price range first; widen only if there aren't enough cars.
PRICE_BANDS = (0.20, 0.35, 0.50, None)


def _clean(record):
    """NaN is not valid JSON, so convert it to None."""
    return {k: (None if pd.isna(v) else v) for k, v in record.items()}


def get_car(car_id):
    """Return details of a car using its ID."""
    car_id = int(car_id)
    if car_id not in car_id_to_index:
        raise ValueError(f"Car ID {car_id} not found.")
    return _clean(metadata.iloc[car_id_to_index[car_id]].to_dict())


def get_cars(skip=0, limit=12):
    """Return paginated car inventory."""
    if skip < 0:
        raise ValueError("Skip cannot be negative.")
    if limit < 1 or limit > 100:
        raise ValueError("Limit must be between 1 and 100.")

    page = metadata.iloc[skip:skip + limit].copy()
    page = page.replace([float("inf"), float("-inf")], float("nan"))
    page = page.astype(object).where(pd.notna(page), None)

    return {
        "total": len(metadata),
        "skip": skip,
        "limit": limit,
        "cars": page.to_dict(orient="records"),
    }


def _pick_diverse(pool, limit, max_per_model):
    """Take the nearest cars, but at most `max_per_model` of any one model."""
    picks, count = [], {}
    for idx in pool:
        m = models[idx]
        if count.get(m, 0) >= max_per_model:
            continue
        count[m] = count.get(m, 0) + 1
        picks.append(idx)
        if len(picks) == limit:
            break
    return picks


def recommend_cars(car_id, limit=5, max_per_model=2):
    """Similar cars: same price range, similar specs, not just same brand/model."""
    car_id = int(car_id)
    if car_id not in car_id_to_index:
        raise ValueError(f"Car ID {car_id} not found.")
    if not isinstance(limit, int) or limit < 1:
        raise ValueError("Limit must be a positive integer.")

    sel = car_id_to_index[car_id]
    sel_price = prices[sel]

    dist = np.linalg.norm(feature_matrix - feature_matrix[sel], axis=1)
    order = np.argsort(dist)          # nearest first
    order = order[order != sel]       # drop the selected car itself

    for band in PRICE_BANDS:
        if band is None:
            pool = order
        else:
            pool = order[np.abs(prices[order] - sel_price) <= band * sel_price]
        picks = _pick_diverse(pool, limit, max_per_model)
        if len(picks) >= limit:
            break

    results = []
    for idx in picks:
        car = _clean(metadata.iloc[idx].to_dict())
        car["similarity_score"] = round(1 / (1 + float(dist[idx])), 4)  # for ranking, not a %
        car["price_diff_pct"] = round(100 * (prices[idx] - sel_price) / sel_price, 1)
        results.append(car)
    return results


if __name__ == "__main__":
    for test_id in list(car_id_to_index)[:3]:
        sel = get_car(test_id)
        print(f"\nSELECTED: {sel['name']} | Rs {sel['selling_price']} | {sel['fuel']} | {sel['engine']}cc")
        for rank, car in enumerate(recommend_cars(test_id), start=1):
            print(f"  #{rank} {car['name']} | Rs {car['selling_price']} "
                  f"({car['price_diff_pct']:+}%) | {car['fuel']} | {car['transmission']} "
                  f"| {car['engine']}cc | score {car['similarity_score']}")