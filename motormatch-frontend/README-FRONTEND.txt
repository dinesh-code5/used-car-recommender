MOTORMATCH FRONTEND

1. Extract this folder into your existing frontend project.
2. Keep your existing package.json and Vite configuration.
3. Install the required dependencies from the frontend directory:

   npm install axios react-router-dom

4. Start the FastAPI backend:

   uvicorn main:app --reload

5. Start Vite:

   npm run dev

6. Open the local URL printed by Vite (usually http://localhost:5173).

API configuration:
- Default backend: http://127.0.0.1:8000
- Optional: create .env in the frontend root:
  VITE_API_BASE_URL=http://127.0.0.1:8000

IMPORTANT:
- The frontend expects GET /api/cars?skip=0&limit=12 to return:
  { status, total, skip, limit, cars: [...] }
- It expects GET /api/cars/{car_id} to return { status, car: {...} }.
- It expects GET /api/recommendations/{car_id}?limit=5 to return
  { status, recommendations: [...] }.
- Search and filters apply to the currently loaded page because the current
  inventory endpoint does not yet support server-side filtering.
- The dataset shown in the conversation has no image URL field, so the UI uses
  a consistent custom car illustration instead of unrelated stock photos.
