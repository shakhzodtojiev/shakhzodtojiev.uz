import { QuizListPage } from "@/components/QuizListPage";
import { siteMetadata } from "@/lib/metadata";

export const generateMetadata = () => siteMetadata("en", "quiz");

export default function Page({ searchParams }: { searchParams: Promise<{ topic?: string; page?: string }> }) {
  return <QuizListPage lang="en" searchParams={searchParams} />;
}
