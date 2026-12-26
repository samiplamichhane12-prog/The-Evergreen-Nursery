import axios from "axios";

export const api = axios.create({
  baseURL: "/api",
  withCredentials: true,
  xsrfCookieName: "csrftoken",
  xsrfHeaderName: "X-CSRFToken",
});

export async function getCollection<T>(path: string): Promise<T[]> {
  const response = await api.get(path);
  const data = response.data;
  return Array.isArray(data) ? data : data.results ?? [];
}
