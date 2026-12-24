import { redirect } from "next/navigation";
import type { NextRequest } from "next/server";
import { call, deviceName, getMe, saveKey, takeFlow, type Answer } from "@/lib/account";
import { ACCOUNT, COMMENTS, safeNext, withNext, type Lang } from "@/lib/copy";

type Finished = { key?: string; new?: boolean; linked?: string };

/** Google, Telegram yoki GitHub odamni shu yerga qaytaradi. Kod bir marta ishlatiladi va hech qayerda qolmaydi. */
export async function GET(request: NextRequest, { params }: { params: Promise<{ provider: string }> }) {
  const { provider } = await params;
  const query = request.nextUrl.searchParams;
  const saved = await takeFlow("login_flow");
  const next = safeNext(await takeFlow("login_next"));
  const lang: Lang = saved.startsWith("en:") ? "en" : "uz";
  const signedIn = Boolean(await getMe().catch(() => null));

  const body = {
    flow: saved.slice(3),
    state: query.get("state") ?? "",
    code: query.get("code") ?? "",
    device: await deviceName(),
  };
  const path = `/providers/${encodeURIComponent(provider)}/finish/`;
  let answer: Answer<Finished>;
  try {
    answer = await call<Finished>(path, { method: "POST", body });
    // Eskirgan kalit yangi kirishga xalaqit bermaydi.
    if (answer.status === 401) answer = await call<Finished>(path, { method: "POST", body, key: null });
  } catch (error) {
    console.error(error);
    answer = { status: 503, errors: { form: "provider" } };
  }

  const { data, errors } = answer;
  if (answer.status < 300 && data?.linked) redirect(`${ACCOUNT[lang].settings}?ulandi=${data.linked}`);
  if (answer.status < 300 && data?.key) {
    await saveKey(data.key);
    if (next) redirect(next + COMMENTS);
    redirect(ACCOUNT[lang].settings + (data.new ? "?yangi" : ""));
  }
  const code = errors.form ?? "provider";
  redirect(signedIn ? `${ACCOUNT[lang].settings}?xato=${code}` : withNext(`${ACCOUNT[lang].login}?xato=${code}`, next));
}
