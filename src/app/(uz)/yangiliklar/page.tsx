import { PostListPage } from "@/components/PostListPage";
import { siteMetadata } from "@/lib/metadata";

export const generateMetadata = () => siteMetadata("uz", "news");

export default function Page({ searchParams }: { searchParams: Promise<{ topic?: string; page?: string }> }) {
  return <PostListPage kind="news" lang="uz" searchParams={searchParams} />;
}
