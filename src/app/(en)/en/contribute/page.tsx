import { ContributePage } from "@/components/ContributePage";
import { siteMetadata } from "@/lib/metadata";

export const generateMetadata = () => siteMetadata("en", "contribute");

export default function Page({ searchParams }: { searchParams: Promise<{ kind?: string }> }) {
  return <ContributePage lang="en" searchParams={searchParams} />;
}
