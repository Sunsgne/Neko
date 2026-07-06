import { request } from "./client";
import type { Alert, AuditEntry, DNSApplyResult, DNSServer, Link, QoSApplyResult, QoSPolicy } from "./types";

export async function listAudit(token?: string): Promise<AuditEntry[]> {
  const env = await request<AuditEntry[]>("GET", "/api/v1/audit", { token });
  return env.data ?? [];
}

export async function listLinks(token?: string): Promise<Link[]> {
  const env = await request<Link[]>("GET", "/api/v1/links", { token });
  return env.data ?? [];
}

export async function createLink(
  body: { device_id: string; name: string; kind: string; isp: string; role: string; target: string },
  token?: string,
): Promise<Link> {
  const env = await request<Link>("POST", "/api/v1/links", { token, body });
  return env.data;
}

export async function deleteLink(id: string, token?: string): Promise<void> {
  await request("DELETE", `/api/v1/links/${id}`, { token });
}

export async function probeLink(id: string, token?: string): Promise<{ link: Link; error?: string }> {
  const env = await request<{ link: Link; error?: string }>("POST", `/api/v1/links/${id}/probe`, { token });
  return env.data;
}

export async function listAlerts(token?: string): Promise<Alert[]> {
  const env = await request<Alert[]>("GET", "/api/v1/alerts", { token });
  return env.data ?? [];
}

export async function listDNSServers(token?: string): Promise<DNSServer[]> {
  const env = await request<DNSServer[]>("GET", "/api/v1/dns/servers", { token });
  return env.data ?? [];
}

export async function createDNSServer(
  body: { kind?: string; address: string; region?: string; isp?: string; supports_ecs?: boolean; latency_ms?: number },
  token?: string,
): Promise<DNSServer> {
  const env = await request<DNSServer>("POST", "/api/v1/dns/servers", { token, body });
  return env.data;
}

export async function deleteDNSServer(id: string, token?: string): Promise<void> {
  await request("DELETE", `/api/v1/dns/servers/${id}`, { token });
}

export async function applyDNS(
  deviceId: string,
  body: { server_ids?: string[]; server_addresses?: string[]; verify_doh_cert?: boolean; username?: string; password?: string; dry_run: boolean },
  token?: string,
): Promise<DNSApplyResult> {
  const env = await request<DNSApplyResult>("POST", `/api/v1/devices/${deviceId}/dns`, { token, body });
  return env.data;
}

export async function listQoSPolicies(token?: string): Promise<QoSPolicy[]> {
  const env = await request<QoSPolicy[]>("GET", "/api/v1/qos/policies", { token });
  return env.data ?? [];
}

export async function createQoSPolicy(
  body: { name: string; target: string; max_limit: string; limit_at?: string; burst_limit?: string; priority?: number; comment?: string },
  token?: string,
): Promise<QoSPolicy> {
  const env = await request<QoSPolicy>("POST", "/api/v1/qos/policies", { token, body });
  return env.data;
}

export async function deleteQoSPolicy(id: string, token?: string): Promise<void> {
  await request("DELETE", `/api/v1/qos/policies/${id}`, { token });
}

export async function applyQoS(
  deviceId: string,
  body: { policy_ids?: string[]; rules?: Array<{ name: string; target: string; max_limit: string; limit_at?: string; burst_limit?: string; priority?: number }>; dry_run: boolean },
  token?: string,
): Promise<QoSApplyResult> {
  const env = await request<QoSApplyResult>("POST", `/api/v1/devices/${deviceId}/qos`, { token, body });
  return env.data;
}
