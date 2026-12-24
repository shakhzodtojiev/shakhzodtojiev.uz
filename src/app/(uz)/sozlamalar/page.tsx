import { privateMetadata } from "@/components/account/EntryPages";
import { SettingsPage } from "@/components/account/SettingsPage";
import { accountCopy } from "@/lib/accountCopy";

type Props = { searchParams: Promise<Record<string, string | string[] | undefined>> };

export const metadata = privateMetadata(accountCopy.uz.settings);

// Har so'rovda yangidan chiziladi: cookie va nonce'ga bog'liq.
export const dynamic = "force-dynamic";

export default function Page(props: Props) {
  return <SettingsPage lang="uz" {...props} />;
}
