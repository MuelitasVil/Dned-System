import axios from "axios";
import { env } from "../config/env";

export const httpClient = axios.create({
  baseURL: env.organizationalApiUrl,
  timeout: 30000,
});

httpClient.interceptors.request.use((config) => {
  const token = sessionStorage.getItem("organizational_access_token")
    ?? localStorage.getItem("organizational_access_token");
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});
