import { ProgramListPage } from "@/components/ProgramListPage";
import { siteMetadata } from "@/lib/metadata";

export const generateMetadata = () => siteMetadata("en", "program");

export default function Page({ searchParams }: { searchParams: Promise<{ topic?: string; page?: string }> }) {
  return <ProgramListPage lang="en" searchParams={searchParams} />;
}
