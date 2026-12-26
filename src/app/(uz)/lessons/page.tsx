import { CourseListPage } from "@/components/CourseListPage";
import { siteMetadata } from "@/lib/metadata";

export const generateMetadata = () => siteMetadata("uz", "course");

export default function Page() {
  return <CourseListPage lang="uz" />;
}
