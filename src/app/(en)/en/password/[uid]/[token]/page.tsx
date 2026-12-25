import { ResetPage, privateMetadata } from "@/components/account/EntryPages";
import { accountCopy } from "@/lib/accountCopy";

type Props = { params: Promise<{ uid: string; token: string }> };

export const metadata = privateMetadata(accountCopy.en.resetTitle);

// Rendered on every request: it depends on the cookie and the nonce.
export const dynamic = "force-dynamic";

export default function Page(props: Props) {
  return <ResetPage lang="en" {...props} />;
}
