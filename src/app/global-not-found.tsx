import type { Metadata } from "next";
import { Shell } from "@/components/Shell";

export const metadata: Metadata = { title: "Bunday sahifa yo‘q / Page not found" };

export default function NotFound() {
  return (
    <Shell lang="uz">
      <main className="notice" id="main">
        <h1>Bunday sahifa yo‘q</h1>
        <p>Havola eskirgan yoki manzil xato yozilgan.</p>
        <a className="cta" href="/">
          Bosh sahifani ochish
        </a>
        <p className="notice-other" lang="en">
          This page doesn’t exist. <a href="/en">Open the English home page</a>
        </p>
      </main>
    </Shell>
  );
}
