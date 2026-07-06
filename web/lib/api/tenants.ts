import { request } from "./client";
import type { Tenant, TenantStatus } from "./types";

export async function listTenants(token?: string, includeStats = true): Promise<Tenant[]> {
  const q = includeStats ? "?include=stats&page_size=200" : "";
  const env = await request<Tenant[]>("GET", `/api/v1/tenants${q}`, { token });
  return env.data ?? [];
}

export async function createTenant(body: { name: string; slug?: string }, token?: string): Promise<Tenant> {
  const env = await request<Tenant>("POST", "/api/v1/tenants", { token, body });
  return env.data;
}

export async function updateTenant(
  id: string,
  body: { name?: string; slug?: string; status?: TenantStatus },
  token?: string,
): Promise<Tenant> {
  const env = await request<Tenant>("PATCH", `/api/v1/tenants/${id}`, { token, body });
  return env.data;
}

export async function deleteTenant(id: string, confirmSlug: string, token?: string): Promise<void> {
  await request("DELETE", `/api/v1/tenants/${id}`, { token, body: { confirm_slug: confirmSlug } });
}
