import axios from "axios";

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 15000,
  headers: { "Content-Type": "application/json" },
});

export const getCars = async ({ skip = 0, limit = 12 } = {}) => {
  const { data } = await api.get("/api/cars", { params: { skip, limit } });
  return data;
};

export const getCarDetails = async (carId) => {
  const { data } = await api.get(`/api/cars/${carId}`);
  return data.car;
};

export const getRecommendations = async (carId, limit = 5) => {
  const { data } = await api.get(`/api/recommendations/${carId}`, {
    params: { limit },
  });
  return data.recommendations || [];
};

export default api;
