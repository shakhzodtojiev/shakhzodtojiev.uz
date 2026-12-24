import type { Metadata } from "next";
import { Shell } from "@/components/Shell";

export const metadata: Metadata = { title: "Bunday sahifa yo‘q" };

export default function NotFound() {
  return (
    <Shell lang="uz">
      <main className="notice" id="main">
        <h1>Bunday sahifa yo‘q</h1>
        <p>Havola eskirgan yoki manzil xato yozilgan.</p>
        <a className="cta" href="/">
          Bosh sahifani ochish
        </a>
      </main>
    </Shell>
  );
}
