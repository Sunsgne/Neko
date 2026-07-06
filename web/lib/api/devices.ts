import { request } from "./client";
import type {
  BatchResult,
  Candidate,
  ConfigApplyResponse,
  ConfigSnapshot,
  ConfigSnapshotDetail,
  ConfigStatement,
  Device,
  DeviceMetrics,
  DeviceRole,
  RestItem,
} from "./types";

export async function listDevices(token?: string, role?: DeviceRole): Promise<Device[]> {
  const q = role ? `?role=${role}` : "";
  const env = await request<Device[]>("GET", `/api/v1/devices${q}`, { token });
  return env.data ?? [];
}

export async function registerDevice(
  input: { name: string; mgmt_address: string; role?: DeviceRole; region?: string },
  token?: string,
): Promise<Device> {
  const env = await request<Device>("POST", "/api/v1/devices", { token, body: input });
  return env.data;
}

export async function getDevice(id: string, token?: string): Promise<Device> {
  const env = await request<Device>("GET", `/api/v1/devices/${id}`, { token });
  return env.data;
}

export async function deleteDevice(id: string, token?: string): Promise<void> {
  await request("DELETE", `/api/v1/devices/${id}`, { token });
}

export async function enrollDevice(id: string, username: string, password: string, token?: string): Promise<Device> {
  const env = await request<Device>("POST", `/api/v1/devices/${id}/enroll`, {
    token, body: { username, password },
  });
  return env.data;
}

export async function pollDevice(id: string, token?: string): Promise<Device> {
  const env = await request<Device>("POST", `/api/v1/devices/${id}/poll`, { token });
  return env.data;
}

export async function getDeviceMetrics(id: string, token?: string): Promise<DeviceMetrics> {
  const env = await request<DeviceMetrics>("GET", `/api/v1/devices/${id}/metrics`, { token });
  return env.data;
}

export async function listSnapshots(id: string, token?: string): Promise<ConfigSnapshot[]> {
  const env = await request<ConfigSnapshot[]>("GET", `/api/v1/devices/${id}/snapshots`, { token });
  return env.data ?? [];
}

export async function takeSnapshot(id: string, token?: string): Promise<ConfigSnapshot> {
  const env = await request<ConfigSnapshot>("POST", `/api/v1/devices/${id}/snapshot`, { token });
  return env.data;
}

export async function getSnapshot(deviceId: string, snapshotId: string, token?: string): Promise<ConfigSnapshotDetail> {
  const env = await request<ConfigSnapshotDetail>("GET", `/api/v1/devices/${deviceId}/snapshots/${snapshotId}`, { token });
  return env.data;
}

export async function restoreSnapshot(deviceId: string, snapshotId: string, token?: string): Promise<ConfigApplyResponse> {
  const env = await request<ConfigApplyResponse>("POST", `/api/v1/devices/${deviceId}/snapshots/${snapshotId}/restore`, { token });
  return env.data;
}

export async function applySnapshotConfig(
  deviceId: string,
  snapshotId: string,
  state: { statements: ConfigStatement[] },
  token?: string,
): Promise<ConfigApplyResponse> {
  const env = await request<ConfigApplyResponse>("POST", `/api/v1/devices/${deviceId}/snapshots/${snapshotId}/apply`, {
    token,
    body: { state },
  });
  return env.data;
}

export async function discover(
  body: { cidr: string; port: number; username: string; password: string },
  token?: string,
): Promise<Candidate[]> {
  const env = await request<Candidate[]>("POST", "/api/v1/discover", { token, body });
  return env.data ?? [];
}

export async function batchOnboard(
  body: { devices: Array<{ name: string; mgmt_address: string; role?: DeviceRole; region?: string }>; username?: string; password?: string },
  token?: string,
): Promise<BatchResult> {
  const env = await request<BatchResult>("POST", "/api/v1/devices/batch", { token, body });
  return env.data;
}

export async function restList(deviceId: string, path: string, token?: string): Promise<{ path: string; items: RestItem[] }> {
  const env = await request<{ path: string; items: RestItem[] }>(
    "GET", `/api/v1/devices/${deviceId}/rest?path=${encodeURIComponent(path)}`, { token });
  return env.data ?? { path, items: [] };
}

export async function restCreate(
  deviceId: string,
  body: { path: string; attributes: Record<string, string>; singleton?: boolean; username?: string; password?: string },
  token?: string,
): Promise<void> {
  await request("POST", `/api/v1/devices/${deviceId}/rest`, { token, body });
}

export async function restUpdate(
  deviceId: string,
  body: { path: string; item_id: string; attributes: Record<string, string>; username?: string; password?: string },
  token?: string,
): Promise<void> {
  await request("PATCH", `/api/v1/devices/${deviceId}/rest`, { token, body });
}

export async function restDelete(deviceId: string, path: string, itemId: string, token?: string): Promise<void> {
  await request("DELETE", `/api/v1/devices/${deviceId}/rest?path=${encodeURIComponent(path)}&item_id=${encodeURIComponent(itemId)}`, { token });
}

export async function orchestrate(
  deviceId: string,
  body: Record<string, unknown>,
  token?: string,
): Promise<import("./types").OrchestrateResult> {
  const env = await request<import("./types").OrchestrateResult>("POST", `/api/v1/devices/${deviceId}/orchestrate`, { token, body });
  return env.data;
}
