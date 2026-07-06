import { request } from "./client";
import type {
  AccelMode,
  AccelPreview,
  AccelProposeResult,
  ChinaSplitResult,
  ChnroutesStatus,
  FabricDeployResult,
} from "./types";

export async function listAccelModes(token?: string): Promise<AccelMode[]> {
  const env = await request<AccelMode[]>("GET", "/api/v1/accel/modes", { token });
  return env.data ?? [];
}

export async function previewAccel(profile: Record<string, unknown>, token?: string): Promise<AccelPreview> {
  const env = await request<AccelPreview>("POST", "/api/v1/accel/preview", { token, body: profile });
  return env.data;
}

export async function proposeAccel(
  body: {
    cpe_device_id: string;
    pop_device_id?: string;
    mode: string;
    local_wan_gateway?: string;
    cpe_overlay?: string;
    pop_public_key?: string;
  },
  token?: string,
): Promise<AccelProposeResult> {
  const env = await request<AccelProposeResult>("POST", "/api/v1/accel/propose", { token, body });
  return env.data;
}

export async function deployFabric(
  body: {
    cpe_device_id: string;
    pop_device_id: string;
    mode: string;
    local_wan_gateway?: string;
    cpe_overlay?: string;
    pop_public_key?: string;
    cpe_public_key?: string;
    overlay_routes?: string[];
    rate_limit?: string;
    rate_target?: string;
    dry_run?: boolean;
    confirm_timeout_sec?: number;
  },
  token?: string,
): Promise<FabricDeployResult> {
  const env = await request<FabricDeployResult>("POST", "/api/v1/fabric/deploy", { token, body });
  return env.data;
}

export async function getChnroutes(token?: string): Promise<ChnroutesStatus> {
  const env = await request<ChnroutesStatus>("GET", "/api/v1/chnroutes", { token });
  return env.data;
}

export async function refreshChnroutes(url?: string, token?: string): Promise<ChnroutesStatus> {
  const env = await request<ChnroutesStatus>("POST", "/api/v1/chnroutes/refresh", { token, body: { url } });
  return env.data;
}

export async function chinaSplit(
  deviceId: string,
  body: Record<string, unknown>,
  token?: string,
): Promise<ChinaSplitResult> {
  const env = await request<ChinaSplitResult>("POST", `/api/v1/devices/${deviceId}/accel/china-split`, { token, body });
  return env.data;
}
