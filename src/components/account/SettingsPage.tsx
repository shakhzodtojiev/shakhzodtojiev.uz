import Link from "next/link";
import { redirect } from "next/navigation";
import type { ReactNode } from "react";
import { getDevices, getMe, getMethods, PROVIDERS, type Me, type Method, type Provider } from "@/lib/account";
import { changeMethod, confirmEmail, endSession, logout, removeAccount, removeScores, saveAccount, savePassword, saveProfile, saveRanked } from "@/lib/accountActions";
import { accountCopy, errorText } from "@/lib/accountCopy";
import { ACCOUNT, formatTime, otherLang, type Lang } from "@/lib/copy";
import { rankingCopy } from "@/lib/rankingCopy";
import { AccountForm, Check, Field, NoEnter, Submit } from "./AccountForm";
import { AvatarForm } from "./AvatarForm";
import { CleanAddress } from "./CleanAddress";
import { EmailSteps } from "./EmailCode";
import { Frame } from "./EntryPages";

type Props = { lang: Lang; searchParams: Promise<Record<string, string | string[] | undefined>> };

function Part({ id, title, text, children }: { id: string; title: string; text?: string; children: ReactNode }) {
  return (
    <section className="part" id={id} aria-labelledby={`${id}-title`}>
      <div>
        <h2 id={`${id}-title`}>{title}</h2>
        {text && <p>{text}</p>}
      </div>
      <div>{children}</div>
    </section>
  );
}

/** Asked before a major change. Accounts without a password don't get the field. */
function Current({ me, lang, hint }: { me: Me; lang: Lang; hint?: string }) {
  if (!me.has_password) return null;
  const label = accountCopy[lang].current;
  return <Field name="current" type="password" label={label} hint={hint} autoComplete="current-password" limit={256} required />;
}

function Methods({ me, lang, ready }: { me: Me; lang: Lang; ready: Record<Method, boolean> }) {
  const t = accountCopy[lang];
  const shown = PROVIDERS.filter((name) => ready[name] || me.identities[name]);
  if (!shown.length) return null;
  return (
    <Part id="methods" title={t.methods} text={t.methodsText}>
      <AccountForm lang={lang} action={changeMethod} done={{ saved: t.unlinked }}>
        <NoEnter />
        <Current me={me} lang={lang} hint={t.methodsCurrent} />
        <ul className="rows">
          {shown.map((name) => {
            const label = me.identities[name];
            return (
              <li key={name}>
                <div>
                  <h3>{t[name]}</h3>
                  <p>{label ? t.connected(label) : t.notConnected}</p>
                </div>
                <Submit kind="quiet" name="do" value={`${label ? "disconnect" : "connect"}:${name}`}>
                  {label ? t.disconnect[name] : t.connect[name]}
                </Submit>
              </li>
            );
          })}
        </ul>
      </AccountForm>
    </Part>
  );
}

async function Devices({ lang }: { lang: Lang }) {
  const t = accountCopy[lang];
  const devices = await getDevices();
  return (
    <Part id="devices" title={t.devices} text={t.devicesText}>
      <AccountForm lang={lang} action={endSession} done={{ saved: t.ended }}>
        <ul className="rows">
          {devices.map((item) => (
            <li key={item.id}>
              <div>
                <h3>{item.device || t.unknownDevice}</h3>
                <p>{item.current ? t.thisDevice : t.seen(formatTime(item.seen_at, lang))}</p>
              </div>
              {!item.current && (
                <Submit kind="quiet" name="id" value={String(item.id)}>
                  {t.end}
                  <span className="hidden">: {item.device || t.unknownDevice}</span>
                </Submit>
              )}
            </li>
          ))}
        </ul>
        {devices.length > 2 && (
          <Submit kind="quiet" name="id" value="0">
            {t.endOthers}
          </Submit>
        )}
      </AccountForm>
    </Part>
  );
}

export async function SettingsPage({ lang, searchParams }: Props) {
  const me = await getMe();
  if (!me) redirect(ACCOUNT[lang].login);
  const t = accountCopy[lang];
  const [query, ready] = await Promise.all([searchParams, getMethods()]);
  const profile = `${ACCOUNT[lang].member}/${me.username}`;

  const linked = PROVIDERS.includes(query.linked as Provider) ? t.linked[query.linked as Provider] : undefined;
  const error = typeof query.error === "string" ? errorText(lang, "form", query.error) : undefined;
  const welcome = query.new !== undefined ? (me.public ? t.welcome : t.welcomeHidden) : undefined;
  const good = linked ?? welcome;
  const r = rankingCopy[lang];

  return (
    <Frame lang={lang} alternate={ACCOUNT[otherLang(lang)].settings} className="settings">
      <header>
        <h1>{t.settings}</h1>
        <div className="actions">
          <Link className="quiet" href={profile}>
            {t.seeProfile}
          </Link>
          {me.admin && (
            <a className="quiet" href={me.admin}>
              {t.adminPanel}
            </a>
          )}
          <form action={logout}>
            <input type="hidden" name="lang" value={lang} />
            <button className="quiet" type="submit">
              {t.logout}
            </button>
          </form>
        </div>
      </header>
      {(good || error) && <CleanAddress />}
      {good && (
        <p className="notice-bar" role="status">
          {good}
        </p>
      )}
      {error && (
        <p className="alert" role="alert">
          {error}
        </p>
      )}

      <Part id="photo" title={t.photo} text={t.photoText}>
        <AvatarForm lang={lang} name={me.name} src={me.avatar} />
      </Part>

      <Part id="profile" title={t.profile} text={t.profileText}>
        <AccountForm lang={lang} action={saveProfile} done={{ saved: t.saved }}>
          <Field name="name" label={t.name} value={me.name} autoComplete="name" limit={60} required />
          <div className="field-row">
            <Field name="work" label={t.work} value={me.work} autoComplete="organization-title" limit={80} />
            <Field name="city" label={t.city} value={me.city} autoComplete="address-level2" limit={60} />
          </div>
          <Field name="about" label={t.about} value={me.about} rows={4} limit={500} />
          <Field name="website" label={t.website} value={me.website} autoComplete="url" inputMode="url" limit={200} />
          <div className="field-row">
            <Field name="telegram" label={t.telegram} value={me.telegram} before="t.me/" limit={64} />
            <Field name="github" label={t.github} value={me.github} before="github.com/" limit={64} />
          </div>
          <Check name="public" label={t.public} checked={me.public} />
          {me.staff && <p className="hint">{t.adminHint}</p>}
          <Submit>{t.save}</Submit>
        </AccountForm>
      </Part>

      <Part id="scores" title={r.part} text={r.partText}>
        {me.staff ? (
          <p>{r.staff}</p>
        ) : (
          <AccountForm lang={lang} action={saveRanked} done={{ saved: t.saved }}>
            <Check name="ranked" label={r.show} checked={me.ranked} />
            <Submit>{t.save}</Submit>
          </AccountForm>
        )}
        <details className="after">
          <summary>{r.removeOpen}</summary>
          <AccountForm lang={lang} action={removeScores} done={{ saved: r.removed }}>
            <Submit kind="danger">{r.remove}</Submit>
          </AccountForm>
        </details>
      </Part>

      <Part id="account" title={t.account} text={t.accountText}>
        <AccountForm lang={lang} action={saveAccount} done={{ saved: t.saved }}>
          <Field name="username" label={t.username} value={me.username} autoComplete="username" limit={150} required />
          <Field name="email" type="email" label={t.email} value={me.email} autoComplete="email" limit={254} />
          <Current me={me} lang={lang} />
          <Submit>{t.save}</Submit>
        </AccountForm>
        {me.email && me.identities.email && ready.email && <p className="hint after">{t.emailConfirmed}</p>}
        {me.email && !me.identities.email && ready.email && (
          <div className="after">
            {/* When the email changes, the code request starts over. */}
            <AccountForm key={me.email} lang={lang} action={confirmEmail}>
              <EmailSteps lang={lang} email={me.email} />
            </AccountForm>
          </div>
        )}
      </Part>

      <Methods me={me} lang={lang} ready={ready} />

      <Part id="password" title={t.passwordTitle} text={me.has_password ? t.passwordText : t.passwordNew}>
        <AccountForm lang={lang} action={savePassword} done={{ saved: t.passwordSaved }}>
          {/* Tells the password manager which account the new password is for. */}
          <input hidden name="username" autoComplete="username" value={me.username} readOnly />
          <Current me={me} lang={lang} />
          <Field name="password" type="password" label={t.newPassword} hint={t.passwordHint} autoComplete="new-password" limit={256} required />
          <Submit>{t.passwordSave}</Submit>
        </AccountForm>
      </Part>

      <Devices lang={lang} />

      <Part id="remove" title={t.remove} text={me.staff ? undefined : t.removeText}>
        {me.staff ? (
          <p>{t.removeStaff}</p>
        ) : (
          <details>
            <summary>{t.removeOpen}</summary>
            <AccountForm lang={lang} action={removeAccount}>
              <Current me={me} lang={lang} />
              <Submit kind="danger">{t.removeDo}</Submit>
            </AccountForm>
          </details>
        )}
      </Part>
    </Frame>
  );
}
