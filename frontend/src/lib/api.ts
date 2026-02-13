import axios from "axios";
import { authStore } from "./auth";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "/api";

const api = axios.create({
  baseURL: API_BASE_URL,
});

api.interceptors.request.use((config) => {
  const token = authStore.getAccessToken();
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const original = error.config;
    if (error.response?.status === 401 && !original._retry) {
      original._retry = true;
      const refresh = authStore.getRefreshToken();
      if (!refresh) {
        authStore.clear();
        return Promise.reject(error);
      }
      const res = await axios.post(`${API_BASE_URL}/auth/refresh/`, { refresh });
      authStore.setTokens(res.data.access, refresh);
      original.headers.Authorization = `Bearer ${res.data.access}`;
      return api(original);
    }
    return Promise.reject(error);
  }
);

export default api;
