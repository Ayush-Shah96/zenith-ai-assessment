import api from "./client";

export async function listResource(resource, params = {}) {
  const { data } = await api.get(`/${resource}/`, { params });
  return data;
}
