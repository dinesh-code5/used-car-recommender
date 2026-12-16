from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from src.recommendation_engine import (
    get_car,
    recommend_cars,
    get_cars
)

app = FastAPI(
    title="Used Car Recommendation API",
    description="API for finding similar used cars",
    version="1.0.0"
)

# Development CORS configuration

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:5173",
        "http://localhost:5174",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:5174",
        "https://motormatch.netlify.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.middleware("http")
async def log_requests(request, call_next):
    print(f"Request: {request.method} {request.url}")
    response = await call_next(request)
    print(f"Response: {response.status_code}")
    return response


@app.get("/")
def home():
    return {
        "message": "Used Car Recommendation API is running",
        "status": "success"
    }


@app.get("/api/cars/{car_id}")
def fetch_car(car_id: int):
    """Fetch details of a particular car."""

    try:
        car = get_car(car_id)
        return {
            "status": "success",
            "car": car
        }

    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )



@app.get("/api/cars")
def fetch_cars(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=12, ge=1, le=100)
):
    """Fetch paginated car inventory."""

    try:
        return {
            "status": "success",
            **get_cars(skip=skip, limit=limit)
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )



@app.get("/api/recommendations/{car_id}")
def fetch_recommendations(
    car_id: int,
    limit: int = Query(default=5, ge=1, le=20)
):
    """Fetch similar cars for a selected car."""

    try:
        selected_car = get_car(car_id)

        recommendations = recommend_cars(
            car_id,
            limit=limit
        )

        return {
            "status": "success",
            "selected_car": selected_car,
            "total_recommendations": len(recommendations),
            "recommendations": recommendations
        }

    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )
