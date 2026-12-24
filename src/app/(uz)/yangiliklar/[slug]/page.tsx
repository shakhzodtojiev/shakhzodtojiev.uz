import { postRoute } from "@/components/PostPage";

const { generateMetadata, Page } = postRoute("news", "uz");

export { generateMetadata };
export default Page;
