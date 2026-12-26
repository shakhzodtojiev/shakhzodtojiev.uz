import { ContributePage } from "@/components/ContributePage";
import { siteMetadata } from "@/lib/metadata";

export const generateMetadata = () => siteMetadata("uz", "contribute");

export default function Page({ searchParams }: { searchParams: Promise<{ kind?: string }> }) {
  return <ContributePage lang="uz" searchParams={searchParams} />;
}
