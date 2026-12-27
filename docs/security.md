# Security and privacy

## Network

- Containers listen on `127.0.0.1` only. nginx is the single way in.
- The API isn't exposed. nginx passes only the admin panel and its static files to Django.
- The database network is internal and has no route to the internet.
- HTTP is redirected to HTTPS, with TLS 1.2 and 1.3 and HSTS for a year.
- The `tasks` container is the only part that calls another site by itself: it reads public issues from `api.github.com`, without a key. What it finds is never published without the owner.

## Containers

- All capabilities are dropped and privilege escalation is off for the site, Django and the backup.
- The site and Django run as ordinary users, not root.
- Memory limits: 512 MB for the site and the database, 384 MB for Django, 128 MB for the backup.
- Logs are capped at 30 MB per container.

## Browser

- A Content-Security-Policy with a new nonce for every page: only the site's own scripts run, frames and plugins are blocked. The one outside address a page can send anything to is the Rust Playground, where exercises run.
- `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy` and `Permissions-Policy` headers.
- Session cookies can't be read by JavaScript.
- Next.js accepts server actions only from the site's own origin, and Django's CSRF protection covers the admin panel.

## Guessing and abuse

- Rate limits in nginx and in Django, per address, per account and for the whole site. The table is in the [API reference](api.md#rate-limits).
- Asking for a password reset gives the same answer whether or not the account exists, and a sign-in to a missing account takes as long as a real one.
- The admin panel's address on the server isn't `/admin/`.
- Names that could be used to pose as the owner are reserved.
- Text a user wrote never goes into an email, so the site can't be used to send someone else's words.

## Input

- Markdown never renders HTML. Comments also leave out features that turn a short text into a huge page, and nesting is limited.
- Avatars are checked for size, type and pixel count before being opened, one at a time, then re-encoded without metadata.
- Links in profiles must be `http` or `https`.
- After signing in, visitors are sent back only to article and community addresses on this site.

## Secrets

- Passwords and keys live in `.env` on the server, outside the code folder. The file isn't in the repository.
- Session keys and email codes are stored only as hashes.
- Password reset addresses are kept out of nginx's log.
- Error logs from mail delivery leave the address out.

## What the site stores about people

| What | Why | Until |
| --- | --- | --- |
| Name, username, email, password hash | The account | The account is deleted |
| Profile details and photo | The public profile | Removed by the member |
| Provider ID and display name | Signing in with Google, Telegram or GitHub | The method is removed |
| Device names and last visits | The list of devices | Signed out, or 60 days without a visit |
| First and best quiz results, number of tries and times | The member's profile, and the ranking if they join it | Deleted by the member, or with the account |
| Comments | Shown under articles and community topics | Deleted by the author or an admin |
| Contact form messages | Replying | Deleted by the owner |
| Addresses in server logs | Security | The logs rotate |

Cookies: `account_key` (sign-in, 90 days), `theme` (light or dark, a year), and `login_flow`, `login_next`, `code_flow` (a sign-in in progress, 10 minutes). There is no analytics and no advertising.

Deleted data stays in backups for up to 14 days.

The public version of this is the privacy page, `src/lib/privacy.ts`. **When the site starts storing something new, update that page and its date in the same change.**

## Known gaps

- Backups are on the same server as the site. A copy elsewhere is still to be set up.
- The admin panel has no second factor.
