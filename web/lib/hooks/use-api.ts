"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {
  createLink,
  deleteLink,
  listDevices,
  listDNSServers,
  listLinks,
  probeLink,
  type Device,
  type Link,
} from "@/lib/api";
import { currentToken } from "@/lib/session";

function token() {
  return currentToken();
}

export function useDevices(role?: Device["role"]) {
  return useQuery({
    queryKey: ["devices", role ?? "all"],
    queryFn: () => listDevices(token(), role),
  });
}

export function useManagedDevices() {
  const q = useDevices();
  return {
    ...q,
    data: (q.data ?? []).filter((d) => d.trust_state === "managed"),
  };
}

export function useLinks() {
  return useQuery({
    queryKey: ["links"],
    queryFn: () => listLinks(token()),
  });
}

export function useLinkMutations() {
  const qc = useQueryClient();
  const invalidate = () => qc.invalidateQueries({ queryKey: ["links"] });

  const create = useMutation({
    mutationFn: (body: Parameters<typeof createLink>[0]) => createLink(body, token()),
    onSuccess: invalidate,
  });
  const remove = useMutation({
    mutationFn: (id: string) => deleteLink(id, token()),
    onSuccess: invalidate,
  });
  const probe = useMutation({
    mutationFn: (id: string) => probeLink(id, token()),
    onSuccess: invalidate,
  });

  return { create, remove, probe, invalidate };
}

export function useDNSServers() {
  return useQuery({
    queryKey: ["dns-servers"],
    queryFn: () => listDNSServers(token()),
  });
}

export function useAlerts() {
  return useQuery({
    queryKey: ["alerts"],
    queryFn: async () => {
      const { listAlerts } = await import("@/lib/api");
      return listAlerts(token());
    },
  });
}

export type { Link };
