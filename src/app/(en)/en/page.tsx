import { Home } from "@/components/Home";
import { siteMetadata } from "@/lib/metadata";

export const generateMetadata = () => siteMetadata("en");

export default function Page({ searchParams }: { searchParams: Promise<{ topic?: string }> }) {
  return <Home lang="en" searchParams={searchParams} />;
}
