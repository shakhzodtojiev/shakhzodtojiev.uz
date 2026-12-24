import { LoginPage, privateMetadata } from "@/components/account/EntryPages";
import { accountCopy } from "@/lib/accountCopy";

type Props = { searchParams: Promise<Record<string, string | string[] | undefined>> };

export const metadata = privateMetadata(accountCopy.en.login);

// Har so'rovda yangidan chiziladi: cookie va nonce'ga bog'liq.
export const dynamic = "force-dynamic";

export default function Page(props: Props) {
  return <LoginPage lang="en" {...props} />;
}
