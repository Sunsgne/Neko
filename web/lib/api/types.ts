export type TenantStatus = "active" | "suspended";

export interface TenantStats {
  device_count: number;
  site_count: number;
  alert_count: number;
  firing_alerts: number;
}

export interface Tenant {
  id: string;
  name: string;
  slug: string;
  status: TenantStatus;
  created_at: string;
  updated_at: string;
  stats?: TenantStats;
}

export type DevicePlatform = "routerboard" | "chr" | "x86" | "unknown";

export type TrustState =
  | "untrusted"
  | "discovered"
  | "authenticated"
  | "enrolled"
  | "managed";

export type DeviceRole = "cpe" | "backbone" | "gateway";

export interface DeviceStatus {
  online: boolean;
  version?: string;
  uptime?: string;
  cpu_load_percent: number;
  free_memory_bytes: number;
  total_memory_bytes: number;
  board_temp_c?: number;
  interfaces_up: number;
  interfaces_total: number;
  last_polled_at?: string | null;
  last_error?: string;
}

export interface InterfaceCapability {
  name: string;
  type: string;
  speed_mbps: number;
  features: string[];
}

export interface CapabilityMatrix {
  routeros_version: string;
  architecture: string;
  board_name: string;
  packages: string[];
  license_level: number;
  device_mode: string;
  interfaces: InterfaceCapability[];
  supports_bgp: boolean;
  supports_ospf: boolean;
  supports_wireguard: boolean;
  supports_container: boolean;
}

export interface Device {
  id: string;
  tenant_id: string;
  name: string;
  mgmt_address: string;
  role: DeviceRole;
  region?: string;
  platform: DevicePlatform;
  model: string;
  serial: string;
  trust_state: TrustState;
  enrolled: boolean;
  capabilities?: CapabilityMatrix | null;
  status?: DeviceStatus | null;
  last_seen_at?: string | null;
  created_at: string;
  updated_at: string;
}

export interface AccelMode {
  mode: string;
  desc: string;
}

export interface AccelPreview {
  mode: string;
  desc: string;
  state: { statements: Array<{ path: string; key: string; attributes: Record<string, string> }> };
  plan: { changes: Array<{ type: string; path: string; key: string; risk: string }>; aggregate_risk: string };
}

export interface Link {
  id: string;
  tenant_id: string;
  device_id?: string;
  name: string;
  kind: "wan" | "overlay";
  isp: string;
  role: "primary" | "backup";
  target?: string;
  status: string;
  latency_ms: number;
  jitter_ms: number;
  loss: number;
  score: number;
  measured_at?: string | null;
}

export interface Alert {
  id: string;
  tenant_id: string;
  device_id: string;
  severity: "info" | "warning" | "critical";
  title: string;
  detail: string;
  state: "firing" | "resolved";
  fired_at: string;
}

export interface DNSServer {
  id: string;
  tenant_id: string;
  kind: string;
  address: string;
  region: string;
  isp: string;
  supports_ecs: boolean;
  healthy: boolean;
  latency_ms: number;
}

export interface AuthUser {
  id: string;
  email: string;
  display_name: string;
  tenant_id: string;
  is_operator: boolean;
}

export interface ConfigState {
  statements: Array<{ path: string; key: string; attributes: Record<string, string> }>;
}

export interface ConfigPlan {
  changes: Array<{ type: string; path: string; key: string; risk: string }>;
  aggregate_risk: string;
}

export interface AccelProposal {
  tunnel: {
    name: string;
    type: string;
    remote_ip: string;
    tunnel_addr: string;
    public_key?: string;
    private_key?: string;
    listen_port?: number;
  };
  cpe_private_key: string;
  cpe_public_key: string;
  pop_peer: string;
  pop_endpoint: string;
  tunnel_interface: string;
  cpe_overlay: string;
  accel: Record<string, unknown>;
  pop_public_key_hint?: string;
}

export interface AccelProposeResult {
  proposal: AccelProposal;
  fabric?: FabricPlan;
  desired: ConfigState;
  plan: ConfigPlan;
  cpe_desired?: ConfigState;
  pop_desired?: ConfigState;
  cpe_plan?: ConfigPlan;
  pop_plan?: ConfigPlan;
}

export interface FabricLink {
  listen_port: number;
  cpe_interface: string;
  pop_interface: string;
  cpe_overlay: string;
  pop_overlay: string;
  pop_gateway: string;
  cpe_private_key: string;
  cpe_public_key: string;
  pop_private_key: string;
  pop_public_key: string;
  cpe_endpoint_host: string;
  pop_endpoint_host: string;
  pop_public_key_hint?: string;
}

export interface FabricPlan {
  link: FabricLink;
  accel: Record<string, unknown>;
  cpe_desired: ConfigState;
  pop_desired: ConfigState;
  cpe_plan: ConfigPlan;
  pop_plan: ConfigPlan;
}

export interface FabricDeployResult {
  dry_run?: boolean;
  fabric?: FabricPlan;
  proposal?: AccelProposal;
  cpe_desired?: ConfigState;
  pop_desired?: ConfigState;
  cpe_plan?: ConfigPlan;
  pop_plan?: ConfigPlan;
  deploy?: {
    pop_result: { status: string; rolled_back?: boolean; reason?: string };
    pop_plan: ConfigPlan;
    cpe_result: { status: string; rolled_back?: boolean; reason?: string };
    cpe_plan: ConfigPlan;
    error?: string;
  };
  error?: string;
}

export type MeshTopology = "hub_spoke" | "transit" | "full_mesh";

export interface MeshSiteInput {
  device_id: string;
  pop_device_id: string;
  prefixes: string[];
  cpe_overlay?: string;
  rate_limit?: string;
  rate_target?: string;
}

export interface MeshLink {
  kind: "cpe_pop" | "pop_pop";
  from_device_id: string;
  to_device_id: string;
  from_iface?: string;
  to_iface?: string;
  from_overlay?: string;
  to_overlay?: string;
  to_gateway?: string;
}

export interface MeshNodePlan {
  device_id: string;
  device_name: string;
  role: string;
  desired: ConfigState;
  plan: ConfigPlan;
}

export interface MeshPlan {
  topology: MeshTopology;
  local_as: number;
  links: MeshLink[];
  nodes: MeshNodePlan[];
  summary: string;
}

export interface MeshDeployResult {
  dry_run?: boolean;
  mesh?: MeshPlan;
  deploy?: {
    results: Array<{
      device_id: string;
      role: string;
      result: { status: string; reason?: string };
      plan: ConfigPlan;
    }>;
    failed: number;
    error?: string;
  };
  error?: string;
}

export interface ConfigSection {
  path: string;
  label: string;
  singleton?: boolean;
}

export interface ConfigSectionGroup {
  menu: string;
  sections: ConfigSection[];
}

export type RestItem = Record<string, unknown>;

export interface SystemInfo {
  version: string;
  store: string;
  auth_enabled: boolean;
}

export interface Uplink {
  name: string;
  gateway: string;
  interface?: string;
  priority?: number;
  weight?: number;
}

export interface OrchestrateResult {
  dry_run?: boolean;
  desired?: ConfigState;
  plan?: ConfigPlan;
  result?: { status: string; rolled_back?: boolean; reason?: string };
  error?: string;
}

export interface ChnroutesStatus {
  url: string;
  count: number;
  updated_at?: string;
  loaded: boolean;
}

export interface ChinaSplitResult {
  dry_run?: boolean;
  script?: string;
  route_count?: number;
  domestic_count?: number;
  overseas_halves?: string[];
  status?: string;
  output?: string;
  error?: string;
}

export interface MetricSeries {
  name: string;
  points: Array<{ t: number; v: number }>;
}

export interface DeviceMetrics {
  enabled: boolean;
  series: MetricSeries[];
}

export interface ConfigSnapshot {
  id: string;
  device_id: string;
  source: string;
  statement_count: number;
  taken_at: string;
}

export interface ConfigStatement {
  path: string;
  key: string;
  attributes: Record<string, string>;
}

export interface ConfigSnapshotDetail extends ConfigSnapshot {
  state: { statements: ConfigStatement[] };
}

export interface ConfigApplyResult {
  status: string;
  rolled_back?: boolean;
  reason?: string;
}

export interface ConfigApplyResponse {
  result: ConfigApplyResult;
  plan?: { changes?: unknown[]; aggregate_risk?: string };
  error?: string;
}

export interface Candidate {
  address: string;
  board: string;
  version: string;
  arch: string;
}

export interface BatchResult {
  created: number;
  enrolled: number;
  results: Array<{ name: string; device_id?: string; enrolled: boolean; error?: string }>;
}

export interface AuditEntry {
  id: string;
  tenant_id: string;
  actor_id: string;
  action: string;
  object_type: string;
  object_id: string;
  at: string;
}

export interface DNSApplyResult {
  dry_run?: boolean;
  desired?: { statements: Array<{ path: string; key: string; attributes: Record<string, string> }> };
  plan?: { changes: Array<{ type: string; risk: string }>; aggregate_risk: string };
  result?: { status: string; reason?: string };
  error?: string;
}

export interface QoSPolicy {
  id: string;
  name: string;
  target: string;
  max_limit: string;
  limit_at?: string;
  burst_limit?: string;
  priority: number;
  comment?: string;
  created_at?: string;
}

export interface QoSApplyResult {
  dry_run?: boolean;
  desired?: { statements: Array<{ path: string; key: string; attributes: Record<string, string> }> };
  plan?: { changes: Array<{ type: string; risk: string }>; aggregate_risk: string };
  result?: { status: string; reason?: string };
  rule_count?: number;
  error?: string;
}
