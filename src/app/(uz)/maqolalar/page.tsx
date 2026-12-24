import { PostListPage } from "@/components/PostListPage";
import { siteMetadata } from "@/lib/metadata";

export const generateMetadata = () => siteMetadata("uz", "article");

export default function Page({ searchParams }: { searchParams: Promise<{ topic?: string; page?: string }> }) {
  return <PostListPage kind="article" lang="uz" searchParams={searchParams} />;
}
