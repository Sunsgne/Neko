import { request } from "./client";
import type { AuthUser } from "./types";

export async function login(email: string, password: string): Promise<{ token: string; user: AuthUser }> {
  const env = await request<{ token: string; user: AuthUser }>("POST", "/api/v1/auth/login", {
    body: { email, password },
  });
  return env.data;
}

export async function logout(token: string): Promise<void> {
  try {
    await request("POST", "/api/v1/auth/logout", { token });
  } catch {
    /* ignore */
  }
}

export async function changePassword(oldPassword: string, newPassword: string, token?: string): Promise<void> {
  await request("POST", "/api/v1/auth/password", { token, body: { old_password: oldPassword, new_password: newPassword } });
}

export async function getSystem(token?: string): Promise<import("./types").SystemInfo> {
  const env = await request<import("./types").SystemInfo>("GET", "/api/v1/system", { token });
  return env.data;
}
