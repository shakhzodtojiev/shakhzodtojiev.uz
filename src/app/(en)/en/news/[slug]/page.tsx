import { postRoute } from "@/components/PostPage";

const { generateMetadata, Page } = postRoute("news", "en");

export { generateMetadata };
export default Page;
