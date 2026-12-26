import { RankingPage } from "@/components/RankingPage";
import { siteMetadata } from "@/lib/metadata";

export const generateMetadata = () => siteMetadata("uz", "ranking");

export default function Page() {
  return <RankingPage lang="uz" />;
}
