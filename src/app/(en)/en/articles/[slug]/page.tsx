import { postRoute } from "@/components/PostPage";

const { generateMetadata, Page } = postRoute("article", "en");

export { generateMetadata };
export default Page;
