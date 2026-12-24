import type { Metadata } from "next";
import Link from "next/link";
import { redirect } from "next/navigation";
import type { ReactNode } from "react";
import { getMe, getMethods, PROVIDERS } from "@/lib/account";
import { emailLogin, forgot, login, reset, signup, startProvider } from "@/lib/accountActions";
import { accountCopy, errorText } from "@/lib/accountCopy";
import { ACCOUNT, otherLang, PATHS, type Lang } from "@/lib/copy";
import { Footer } from "../Footer";
import { Header } from "../Header";
import { AccountForm, Field, Submit } from "./AccountForm";
import { EmailSteps } from "./EmailCode";

type Query = { searchParams: Promise<Record<string, string | string[] | undefined>> };

export const privateMetadata = (title: string): Metadata => ({
  title: `${title}, shakhzodtojiev.uz`,
  robots: { index: false },
  // Parolni tiklash manzilidagi kalit boshqa saytga o'tib ketmaydi, o'z formalarimiz esa ishlayveradi.
  referrer: "same-origin",
});

export function Frame({ lang, alternate, className, children }: { lang: Lang; alternate: string; className: string; children: ReactNode }) {
  return (
    <>
      <Header lang={lang} alternate={alternate} />
      <main className={className} id="main">
        {children}
      </main>
      <div className="band">
        <Footer lang={lang} />
      </div>
    </>
  );
}

/** Telegram, GitHub va email tugmalari. Kaliti qo'yilmagan usul chiqmaydi. */
async function OtherWays({ lang, email }: { lang: Lang; email: boolean }) {
  const t = accountCopy[lang];
  const ready = await getMethods();
  const providers = PROVIDERS.filter((name) => ready[name]);
  const withEmail = email && ready.email;
  if (!providers.length && !withEmail) return null;
  return (
    <div className="ways">
      <p className="ways-or">
        <span>{t.or}</span>
      </p>
      {providers.map((name) => (
        <AccountForm key={name} lang={lang} action={startProvider}>
          <input type="hidden" name="provider" value={name} />
          <Submit kind="quiet">{t.with[name]}</Submit>
        </AccountForm>
      ))}
      {withEmail && (
        <Link className="quiet" href={`${ACCOUNT[lang].login}?usul=email`}>
          {t.with.email}
        </Link>
      )}
      <p className="hint">{t.firstTime}</p>
    </div>
  );
}

export async function LoginPage({ lang, searchParams }: { lang: Lang } & Query) {
  if (await getMe()) redirect(ACCOUNT[lang].settings);
  const t = accountCopy[lang];
  const { xato, usul } = await searchParams;
  const byEmail = usul === "email" && (await getMethods()).email;
  const error = typeof xato === "string" ? errorText(lang, "form", xato) : undefined;
  return (
    <Frame lang={lang} alternate={ACCOUNT[otherLang(lang)].login} className="entry">
      <h1>{t.login}</h1>
      {error && (
        <p className="alert" role="alert">
          {error}
        </p>
      )}
      {byEmail ? (
        <>
          <AccountForm lang={lang} action={emailLogin}>
            <EmailSteps lang={lang} />
          </AccountForm>
          <Link className="quiet" href={ACCOUNT[lang].login}>
            {t.withPassword}
          </Link>
        </>
      ) : (
        <AccountForm lang={lang} action={login}>
          <Field name="login" label={t.loginOrEmail} autoComplete="username" limit={254} required />
          <Field name="password" type="password" label={t.password} autoComplete="current-password" limit={256} required />
          <div className="actions">
            <Submit>{t.login}</Submit>
            <Link className="beside" href={ACCOUNT[lang].forgot}>
              {t.forgot}
            </Link>
          </div>
        </AccountForm>
      )}
      <OtherWays lang={lang} email={!byEmail} />
      <p className="entry-other">
        {t.noAccount} <Link href={ACCOUNT[lang].signup}>{t.signup}</Link>
      </p>
    </Frame>
  );
}

export async function SignupPage({ lang }: { lang: Lang }) {
  if (await getMe()) redirect(ACCOUNT[lang].settings);
  const t = accountCopy[lang];
  return (
    <Frame lang={lang} alternate={ACCOUNT[otherLang(lang)].signup} className="entry">
      <h1>{t.signup}</h1>
      <AccountForm lang={lang} action={signup}>
        <Field name="name" label={t.name} autoComplete="name" limit={60} required />
        <Field name="username" label={t.username} hint={t.usernameHint} autoComplete="username" limit={30} required />
        <Field name="email" type="email" label={t.email} hint={t.emailHint} autoComplete="email" limit={254} />
        <Field name="password" type="password" label={t.password} hint={t.passwordHint} autoComplete="new-password" limit={256} required />
        <div className="trap" aria-hidden="true">
          <label htmlFor="website">Website</label>
          <input id="website" name="website" type="text" tabIndex={-1} autoComplete="off" />
        </div>
        <Submit>{t.signup}</Submit>
      </AccountForm>
      <OtherWays lang={lang} email />
      <p className="entry-other">
        {t.haveAccount} <Link href={ACCOUNT[lang].login}>{t.login}</Link>
      </p>
    </Frame>
  );
}

export async function ForgotPage({ lang }: { lang: Lang }) {
  const t = accountCopy[lang];
  const { email } = await getMethods();
  return (
    <Frame lang={lang} alternate={ACCOUNT[otherLang(lang)].forgot} className="entry">
      <h1>{t.forgotTitle}</h1>
      <p className="entry-lead">{email ? t.forgotText : t.forgotOff}</p>
      {email ? (
        <AccountForm lang={lang} action={forgot} done={{ sent: t.forgotSent }}>
          <Field name="login" label={t.loginOrEmail} autoComplete="username" limit={254} required />
          <Submit>{t.forgotSend}</Submit>
        </AccountForm>
      ) : (
        <Link className="cta" href={`${PATHS[lang].home}#write`}>
          {t.writeMe}
        </Link>
      )}
    </Frame>
  );
}

export async function ResetPage({ lang, params }: { lang: Lang; params: Promise<{ uid: string; token: string }> }) {
  const t = accountCopy[lang];
  const { uid, token } = await params;
  return (
    <Frame lang={lang} alternate={`${ACCOUNT[otherLang(lang)].forgot}/${uid}/${token}`} className="entry">
      <h1>{t.resetTitle}</h1>
      <AccountForm lang={lang} action={reset}>
        <input type="hidden" name="uid" value={uid} />
        <input type="hidden" name="token" value={token} />
        <Field name="password" type="password" label={t.newPassword} hint={t.passwordHint} autoComplete="new-password" limit={256} required />
        <Submit>{t.resetSave}</Submit>
      </AccountForm>
      <p className="entry-other">
        <Link href={ACCOUNT[lang].forgot}>{t.forgotSend}</Link>
      </p>
    </Frame>
  );
}
