import { ResetPage, privateMetadata } from "@/components/account/EntryPages";
import { accountCopy } from "@/lib/accountCopy";

type Props = { params: Promise<{ uid: string; token: string }> };

export const metadata = privateMetadata(accountCopy.uz.resetTitle);

// Har so'rovda yangidan chiziladi: cookie va nonce'ga bog'liq.
export const dynamic = "force-dynamic";

export default function Page(props: Props) {
  return <ResetPage lang="uz" {...props} />;
}
