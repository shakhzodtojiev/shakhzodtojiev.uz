import { CourseListPage } from "@/components/CourseListPage";
import { siteMetadata } from "@/lib/metadata";

export const generateMetadata = () => siteMetadata("en", "course");

export default function Page() {
  return <CourseListPage lang="en" />;
}
