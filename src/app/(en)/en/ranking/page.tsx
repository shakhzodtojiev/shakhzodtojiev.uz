import { RankingPage } from "@/components/RankingPage";
import { siteMetadata } from "@/lib/metadata";

export const generateMetadata = () => siteMetadata("en", "ranking");

export default function Page() {
  return <RankingPage lang="en" />;
}
