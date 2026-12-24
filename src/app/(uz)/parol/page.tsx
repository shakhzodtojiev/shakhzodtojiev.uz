import { ForgotPage, privateMetadata } from "@/components/account/EntryPages";
import { accountCopy } from "@/lib/accountCopy";

export const metadata = privateMetadata(accountCopy.uz.forgotTitle);

// Har so'rovda yangidan chiziladi: cookie va nonce'ga bog'liq.
export const dynamic = "force-dynamic";

export default function Page() {
  return <ForgotPage lang="uz" />;
}
