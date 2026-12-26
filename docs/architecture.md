# Architecture

## Overview

```mermaid
flowchart LR
  B[Browser] -->|HTTPS| N[nginx on the server]
  N -->|pages and pictures| W[web: Next.js]
  N -->|admin panel only| D[django: API and admin]
  W -->|/api/v1 inside Docker| D
  D --> P[(db: PostgreSQL)]
  K[backup] -->|daily dump| P
  K -->|daily archive| M[(media volume)]
  D --> M
```

Four containers run under one Compose project named `shakhzodtojiev`:

| Container | Job | Reachable from |
| --- | --- | --- |
| `web` | Renders the pages, handles forms and cookies | `127.0.0.1:3100` on the host |
| `django` | API for the site, admin panel, uploaded pictures | `127.0.0.1:8100` on the host |
| `db` | PostgreSQL 18 | `django` and `backup` only |
| `backup` | Daily copies of the database and pictures | Nothing |

There are two Docker networks. `web` joins the site and Django. `data` joins Django, the database and the backup, and is marked `internal`, so the database has no route to the internet.

## Design decisions

- **The browser never talks to the API.** Every API call is made by the Next.js server. nginx passes only the admin panel and its static files to Django, so `/api/v1` isn't public. There is no CORS setup and no token in browser JavaScript.
- **The site owns the words, the API owns the rules.** Django returns error codes such as `{"errors": {"username": "taken"}}`. The wording in both languages lives in `src/lib/*Copy.ts`.
- **Forms work without JavaScript.** Sign-in, sign-up, settings, quizzes and the contact form are server actions on plain HTML forms. Replying to, editing and deleting comments needs JavaScript.
- **The site outlives a slow or stopped backend where it can.** An article opens even if its comments fail to load, and a form reports a failure instead of crashing the page. The page content itself comes from Django and is cached for 60 seconds.
- **An older version keeps working with a newer database.** Columns added later have database defaults and almost all cascades run inside PostgreSQL, so most rollbacks need only the previous code.

## What a request goes through

**Opening an article**

1. nginx ends HTTPS, applies the rate limit and passes the request to `web`.
2. `src/proxy.ts` creates a nonce and the Content-Security-Policy for this response.
3. The page calls `/posts/<slug>/` (cached for 60 seconds) and `/posts/<slug>/comments/` (never cached, sent with the visitor's session key if there is one).
4. React renders the page on the server. Only the interactive pieces, such as the theme switch and the comment tools, send JavaScript.

**Submitting a form**

1. The form calls a server action in `src/lib/accountActions.ts`, `commentActions.ts` or `actions.ts`.
2. The action calls Django with the session key from the `account_key` cookie and the visitor's address from `X-Real-IP`.
3. Django checks rate limits, permissions and input, then answers with data or error codes.
4. The page is rendered again with the new values, or the form shows the error next to the field.

**Changing something in the admin panel**

The change shows on the site within a minute, when the 60-second cache runs out. Comments and account pages aren't cached.

## Code map

```
src/
  proxy.ts               Content-Security-Policy with a nonce per request
  app/(uz)/              Uzbek routes, at the root of the site
  app/(en)/en/           English routes, under /en
  app/auth/[provider]/   Where Google, Telegram and GitHub send people back
  app/feed.xml/          RSS feed
  app/sitemap.ts         Sitemap
  app/globals.css        The whole design: colors, layout, components
  components/            Pages and their parts, shared by both languages
  components/account/    Sign-in, sign-up, settings, member profile
  components/comments/   Comment list, form and tools
  lib/api.ts             Public content from Django
  lib/account.ts         Session cookie, authenticated calls, device name
  lib/copy.ts            Site texts and the addresses of all pages
  lib/accountCopy.ts     Texts and error messages for accounts
  lib/commentCopy.ts     Texts and error messages for comments
  lib/courseCopy.ts      Texts for courses and lessons
  lib/quizCopy.ts        Texts for quizzes
  lib/programCopy.ts     Texts for open source programs
  lib/privacy.ts         The privacy page

backend/
  config/                Settings, root URLs
  portfolio/             Home page, articles, news, community topics, projects, topics, pictures, messages
  accounts/              Members, sessions, sign-in methods, emails, user admin
  comments/              Comments and their moderation
  quizzes/               Quizzes and their questions
  courses/               Courses: articles in order as lessons, with their quizzes
  opensource/            Open source programs with installation steps
  locale/uz/             Uzbek translations missing from Django

content/lessons/         Lessons written as files, one folder each
content/open-source/     Open source programs written as files, one folder each

ops/
  deploy.sh              Sends the latest commit to the server, run on a computer
  server.sh              Builds, starts and publishes the site, run on the server
  add-lesson.sh          Publishes a lesson from content/lessons, run on the server
  add-program.sh         Publishes a program from content/open-source, run on the server
  kalitlar.sh            Asks for the sign-in keys and writes them to .env
  backup.sh              The loop inside the backup container
  nginx.conf             The site's nginx config
```

Route files under `src/app` are thin: each one names the language and hands over to a component, so both languages share the same code.

## Main libraries

| Library | Why it's here |
| --- | --- |
| `react-markdown`, `remark-gfm`, `rehype-highlight` | Articles and comments in Markdown, with code highlighting |
| `@fontsource-variable/archivo` | The font, served from the site itself |
| `gunicorn`, `whitenoise` | Runs Django and serves the admin panel's static files |
| `pillow` | Resizes pictures and strips their metadata |
| `pyjwt` | Checks the signed answers from Google and Telegram |
| `psycopg` | PostgreSQL driver |

There is no CSS framework, component library, state manager or analytics.
