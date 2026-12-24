import { connection } from "next/server";
import { Home } from "@/components/Home";
import { siteMetadata } from "@/lib/metadata";

export async function generateMetadata() {
  await connection();
  return siteMetadata("uz");
}

export default function Page() {
  return <Home lang="uz" />;
}
