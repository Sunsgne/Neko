import type { Metadata } from "next";
import "./globals.css";
import { AppShell } from "@/components/app-shell";
import { QueryProvider } from "@/components/providers";

export const metadata: Metadata = {
  title: "Neko SD-WAN · Control Plane",
  description: "基于 RouterOS 的 SD-WAN 平台 — 网络加速与企业组网",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="zh-CN">
      <body>
        <QueryProvider>
          <AppShell>{children}</AppShell>
        </QueryProvider>
      </body>
    </html>
  );
}
