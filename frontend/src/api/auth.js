import api from "./client";

export async function login(username, password) {
  const { data } = await api.post("/auth/token/", { username, password });
  localStorage.setItem("zenith_access", data.access);
  localStorage.setItem("zenith_refresh", data.refresh);
  return data;
}

export async function me() {
  const { data } = await api.get("/auth/me/");
  return data;
}

export function logout() {
  localStorage.removeItem("zenith_access");
  localStorage.removeItem("zenith_refresh");
}
