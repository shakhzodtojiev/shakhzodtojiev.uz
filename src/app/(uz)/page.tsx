import { Home } from "@/components/Home";
import { siteMetadata } from "@/lib/metadata";

export const generateMetadata = () => siteMetadata("uz");

export default function Page({ searchParams }: { searchParams: Promise<{ topic?: string }> }) {
  return <Home lang="uz" searchParams={searchParams} />;
}
