import { PostListPage } from "@/components/PostListPage";
import { siteMetadata } from "@/lib/metadata";

export const generateMetadata = () => siteMetadata("en", "discussion");

export default function Page({ searchParams }: { searchParams: Promise<{ topic?: string; page?: string }> }) {
  return <PostListPage kind="discussion" lang="en" searchParams={searchParams} />;
}
