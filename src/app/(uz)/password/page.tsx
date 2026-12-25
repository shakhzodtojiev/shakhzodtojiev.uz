import { ForgotPage, privateMetadata } from "@/components/account/EntryPages";
import { accountCopy } from "@/lib/accountCopy";

export const metadata = privateMetadata(accountCopy.uz.forgotTitle);

// Rendered on every request: it depends on the cookie and the nonce.
export const dynamic = "force-dynamic";

export default function Page() {
  return <ForgotPage lang="uz" />;
}
