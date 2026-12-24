import type { ReactNode } from "react";
import { Shell, siteViewport } from "@/components/Shell";

export const generateViewport = siteViewport;

export default function Layout({ children }: { children: ReactNode }) {
  return <Shell lang="en">{children}</Shell>;
}
