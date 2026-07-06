import { request } from "./client";
import type { MeshDeployResult, MeshSiteInput, MeshTopology } from "./types";

export async function deployMesh(
  body: {
    topology: MeshTopology;
    local_as?: number;
    sites: MeshSiteInput[];
    backbone_path?: string[];
    rr_device_id?: string;
    dry_run?: boolean;
    confirm_timeout_sec?: number;
  },
  token?: string,
): Promise<MeshDeployResult> {
  const env = await request<MeshDeployResult>("POST", "/api/v1/mesh/deploy", { token, body });
  return env.data;
}
