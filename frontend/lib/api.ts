import axios from "axios";

const api = axios.create({ baseURL: "http://localhost:8000/api" });

export const getDashboard = () => api.get("/dashboard");
export const getForecast = (params: { category?: string; horizon?: number }) =>
  api.get("/forecast", { params });
export const getAlerts = () => api.get("/alerts");
export const getInsights = () => api.get("/insights");
export const getReportUrl = () => `http://localhost:8000/api/report`;