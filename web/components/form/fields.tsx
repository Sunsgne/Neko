"use client";

import React from "react";
import { cn } from "@/lib/cn";

export function Field({
  label,
  children,
  className,
}: {
  label: string;
  children: React.ReactNode;
  className?: string;
}) {
  return (
    <label className={cn("block space-y-1.5", className)}>
      <span className="text-xs font-medium text-muted">{label}</span>
      {children}
    </label>
  );
}

export function TextInput(props: React.InputHTMLAttributes<HTMLInputElement>) {
  return (
    <input
      {...props}
      className={cn(
        "w-full rounded-lg border border-border bg-background/60 px-3 py-2 text-sm outline-none ring-primary/30 focus:ring-2",
        props.className,
      )}
    />
  );
}

export function SelectInput(props: React.SelectHTMLAttributes<HTMLSelectElement>) {
  return (
    <select
      {...props}
      className={cn(
        "w-full rounded-lg border border-border bg-background/60 px-3 py-2 text-sm outline-none ring-primary/30 focus:ring-2",
        props.className,
      )}
    />
  );
}

export function DeviceSelect({
  devices,
  value,
  onChange,
  filterManaged = true,
}: {
  devices: Array<{ id: string; name: string; trust_state?: string }>;
  value: string;
  onChange: (id: string) => void;
  filterManaged?: boolean;
}) {
  const list = filterManaged ? devices.filter((d) => d.trust_state === "managed") : devices;
  return (
    <SelectInput value={value} onChange={(e) => onChange(e.target.value)}>
      {list.map((d) => (
        <option key={d.id} value={d.id}>
          {d.name}
        </option>
      ))}
    </SelectInput>
  );
}
