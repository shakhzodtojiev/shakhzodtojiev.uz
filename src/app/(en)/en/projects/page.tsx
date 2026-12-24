import { ProjectsPage } from "@/components/ProjectsPage";
import { siteMetadata } from "@/lib/metadata";

export const generateMetadata = () => siteMetadata("en", "projects");

export default function Page() {
  return <ProjectsPage lang="en" />;
}
