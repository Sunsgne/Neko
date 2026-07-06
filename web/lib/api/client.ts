export const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8080";

export function baseURL(): string {
  if (typeof window === "undefined") {
    return process.env.NEKO_API_INTERNAL_URL || API_BASE_URL;
  }
  return API_BASE_URL;
}

export interface Envelope<T> {
  data: T;
  meta?: { page: number; page_size: number; total: number };
}

export class ApiError extends Error {
  status: number;
  code: string;
  constructor(status: number, code: string, message: string) {
    super(message);
    this.status = status;
    this.code = code;
  }
}

export function authHeaders(token?: string): Record<string, string> {
  const h: Record<string, string> = { "Content-Type": "application/json" };
  if (token) h["Authorization"] = `Bearer ${token}`;
  return h;
}

export async function request<T>(
  method: string,
  path: string,
  opts: { token?: string; body?: unknown } = {},
): Promise<Envelope<T>> {
  const res = await fetch(`${baseURL()}${path}`, {
    method,
    headers: authHeaders(opts.token),
    body: opts.body !== undefined ? JSON.stringify(opts.body) : undefined,
    cache: "no-store",
  });
  const text = await res.text();
  const json = text ? JSON.parse(text) : {};
  if (!res.ok) {
    const err = json?.error ?? {};
    if (res.status === 401 && typeof window !== "undefined") {
      for (const c of ["neko_token", "neko_email", "neko_role"]) {
        document.cookie = `${c}=; path=/; max-age=0`;
      }
      const next = encodeURIComponent(window.location.pathname);
      window.location.href = `/login?next=${next}`;
    }
    throw new ApiError(res.status, err.code ?? "error", err.message ?? `request failed: ${res.status}`);
  }
  return json as Envelope<T>;
}
