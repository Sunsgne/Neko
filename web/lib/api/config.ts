import { request } from "./client";
import type { ConfigSectionGroup } from "./types";

export async function listConfigSections(token?: string): Promise<string[]> {
  const env = await request<string[]>("GET", "/api/v1/config/sections", { token });
  return env.data ?? [];
}

export async function getConfigCatalog(token?: string): Promise<ConfigSectionGroup[]> {
  const env = await request<ConfigSectionGroup[]>("GET", "/api/v1/config/catalog", { token });
  return env.data ?? [];
}
