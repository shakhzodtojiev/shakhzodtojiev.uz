import { QuizListPage } from "@/components/QuizListPage";
import { siteMetadata } from "@/lib/metadata";

export const generateMetadata = () => siteMetadata("uz", "quiz");

export default function Page({ searchParams }: { searchParams: Promise<{ topic?: string; page?: string }> }) {
  return <QuizListPage lang="uz" searchParams={searchParams} />;
}
