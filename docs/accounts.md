# Accounts and sign-in

## Ways to sign in

| Method | Needs | Callback address |
| --- | --- | --- |
| Username or email with a password | Nothing, always on | |
| Google | `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET` | `https://shakhzodtojiev.uz/auth/google/callback` |
| Telegram | `TELEGRAM_CLIENT_ID`, `TELEGRAM_CLIENT_SECRET` | `https://shakhzodtojiev.uz/auth/telegram/callback` |
| GitHub | `GITHUB_CLIENT_ID`, `GITHUB_CLIENT_SECRET` | `https://shakhzodtojiev.uz/auth/github/callback` |
| Email code, password reset | `EMAIL_HOST` and the other `EMAIL_*` settings | |

A method without its settings doesn't appear on the site, and its API endpoints return 404.

## Adding the keys

Where each key comes from:

- **Google:** Google Cloud Console, Google Auth Platform, **Clients**, a client of type *Web application* with the callback address above.
- **GitHub:** Settings, Developer settings, **OAuth Apps**, with the callback address above.
- **Telegram:** @BotFather, your bot, **Login Widget**. Allow both `https://shakhzodtojiev.uz` and the callback address.
- **Email:** a Gmail account with an app password.

Then run this on your computer. It asks for each pair, writes them to `.env` on the server and restarts Django. Press Enter to skip a method. Secrets aren't shown while you type.

```sh
ssh -t my-server 'bash /var/www/shakhzodtojiev.uz/src/ops/kalitlar.sh'
```

Never put keys in the repository or in a chat.

## How provider sign-in works

```mermaid
sequenceDiagram
  participant B as Browser
  participant W as Next.js
  participant D as Django
  participant P as Provider
  B->>W: presses "Continue with Google"
  W->>D: providers/google/start
  D-->>W: address, signed flow record
  W-->>B: redirect, flow kept in a cookie
  B->>P: signs in there
  P-->>B: redirect to /auth/google/callback
  B->>W: code, state, flow cookie
  W->>D: providers/google/finish
  D->>P: exchanges the code, using the secret and PKCE
  P-->>D: who the person is
  D-->>W: session key
  W-->>B: account_key cookie
```

- The flow record is signed, tied to this browser and valid for 10 minutes. It holds the `state` value and the PKCE verifier.
- Google and Telegram use OpenID Connect. Django checks the signature, the issuer, the audience and the expiry of the answer.
- GitHub is asked for the public profile only. No permission is requested.
- Google is asked for `openid profile`, so the email address never arrives.
- No provider token is stored. Only the provider's ID for the person and their display name are kept.

**First visit.** Someone new gets an account with a username based on their name at the provider, or a random one. The profile starts hidden and the member can change everything in settings.

**Linking.** A signed-in member links methods in settings. The flow finishes only for the account that started it. One Google, Telegram or GitHub account can belong to one member.

**The owner should link, not sign in.** Signing in with Google while signed out opens a new account. To use Google with the admin account, sign in with the password first and link Google in settings.

## Email

- A code has six digits, works for 10 minutes, once, in the browser that asked for it, and dies after five wrong tries.
- A reset link works for one hour and once.
- An email typed into settings is unconfirmed until its owner enters a code or uses a reset link. An unconfirmed email can't be used to sign in with a code.
- Confirming an email through a reset link removes sign-in methods that were linked before, because someone else may have opened the account with that address.

## Sessions

Signing in creates a random key. The browser keeps it in the `account_key` cookie, which is `HttpOnly`, `SameSite=Lax`, `Secure` over HTTPS and lasts 90 days. The database keeps only its SHA-256 hash.

A session ends when:

- the member signs out, here or from the list of devices
- the password changes (the device that changed it stays signed in)
- the account is blocked
- the device hasn't visited for 60 days

Site sessions and the admin panel's sessions are separate.

## Passwords

Django hashes them. A new password needs at least 8 characters, can't be all digits, can't be a common password and can't resemble the member's name, username or email.

Changing the username, email or password, linking or removing a method, and deleting the account all ask for the current password. A member without a password must have signed in within the last 15 minutes.

The last remaining way into an account can't be removed.

## Usernames

3 to 30 characters: lowercase Latin letters, digits and `_`, starting with a letter. Uppercase input is lowercased. Reserved names can be taken only by a superuser, see the [admin guide](admin-guide.md#reserved-usernames).
