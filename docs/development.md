# Development

## Setup

You need Docker, Node.js 22 or newer and pnpm. Run the backend in Docker and the site on your computer, so changes show at once:

```sh
cp .env.example .env            # fill in the two passwords
docker compose up -d --build db django
pnpm install
DJANGO_API_URL=http://localhost:8100/api/v1 pnpm dev
```

The site opens at http://localhost:3000, the admin panel at http://localhost:8100/admin/. For preview links from the panel to match, set `SITE_URL=http://localhost:3000` in `.env`.

The Django image holds a copy of the code. After changing the backend, rebuild it:

```sh
docker compose up -d --build django
```

## Checks

Run these before every push:

```sh
pnpm type-check
docker compose exec django python manage.py test
pnpm build
```

There are 203 backend tests. They cover sign-up and sign-in, sessions, providers (with signed test tokens), email codes, comments, publishing, the community, quizzes, results and the ranking, courses, exercises, open source programs, open tasks, pictures and the admin panel. They need the database container, and no test reaches the internet.

When you change a lesson with Rust in it, also run `node --experimental-strip-types ops/check-lessons.mts`. It needs Rust on your computer.

GitHub runs the same checks on every push to `master` and on every pull request, see `.github/workflows/checks.yml`. It checks the Rust code in the lessons, builds the server's own Docker images, runs the backend tests, looks for missing migrations, publishes the Rust course and everything in `content/open-source`, `content/articles` and `content/tasks` into the empty database and opens the main pages. The run makes its own random passwords and needs no secrets. A failed run doesn't touch the live site, because deploying is always a separate step.

## Branches and commits

There is one branch, `master`, and all work goes to it. A push doesn't deploy anything, see [Deployment](deployment.md#updating).

## Database changes

```sh
docker compose run --rm --user "$(id -u)" -v "$PWD/backend:/src" -w /src django python manage.py makemigrations
```

- Give new required columns a `db_default`, so the previous version of the code can still write rows after a rollback.
- Migrations that load content must not overwrite text the owner has changed.

## Texts and translations

| Text | Where |
| --- | --- |
| Site pages | `src/lib/copy.ts` |
| Accounts and their error messages | `src/lib/accountCopy.ts` |
| Comments | `src/lib/commentCopy.ts` |
| Privacy page | `src/lib/privacy.ts` |
| Emails | `backend/accounts/mail.py` |
| Admin panel | Uzbek names in the models and admin classes |
| Django's own admin texts | `backend/locale/uz/LC_MESSAGES/*.po` |

Uzbek and English sit side by side in the `*Copy.ts` files, and TypeScript refuses a text that exists in only one of them. After changing a `.po` file, compile it to `.mo` with `msgfmt` and commit both, because the image has no gettext.

## Conventions

- Code, comments, commit messages and docs are in English. So are page addresses, with `/en` in front on the English side. Only the texts people read are in Uzbek.
- Comments say why, not what.
- The API returns codes, never sentences. A new code needs its wording in both languages.
- Colors are CSS variables with a light and a dark value, defined at the top of `src/app/globals.css`.
- A new dependency needs a reason. The site has no CSS framework and no client-side state library.

## Adding things

**A page:** put the component in `src/components`, add its address to `src/lib/copy.ts`, then add a thin route file under both `src/app/(uz)` and `src/app/(en)/en`. If the address is a new top-level name, add it to the forbidden `ADMIN_PATH` names in `ops/server.sh`.

**A script that publishes files** (`ops/add-*.sh`) uses `../.env`, as on the server. On your computer run it with `ENV_FILE=.env`:

```sh
ENV_FILE=.env bash ops/add-program.sh nextcloud
```

**An API endpoint:** extend `MemberView` for signed-in members or `PublicView` for everyone, and give it a `throttle_scope`.

**A sign-in provider:** add a class to `backend/accounts/providers.py`, its name to `LOGIN_PROVIDERS` in the settings, `Identity.Provider` and `PROVIDERS` in `src/lib/account.ts`, its variables to `docker-compose.yml` and `.env.example`, its address to `form-action` in `src/proxy.ts`, a question to `ops/kalitlar.sh` and a line to the privacy page.
