# Deployment and operations

The site runs on one server with Docker, nginx and certbot. Other sites live on the same server. Nothing here touches their files or containers.

## Layout on the server

```
/var/www/shakhzodtojiev.uz/
  .env        Passwords and keys, never in git
  src/        The code
  backups/    Database dumps and picture archives
  acme/       Used by certbot to prove the domain is ours
```

nginx's file is `/etc/nginx/sites-enabled/shakhzodtojiev.uz`. It is written again from `ops/nginx.conf` on every deploy, so change it in the repo and not on the server.

`my-server` in the commands below stands for your server: use its host name from `~/.ssh/config`.

## First install

The server needs Docker with Compose, nginx, certbot and a user with `sudo`. The domain has to point to the server already.

```sh
./ops/deploy.sh my-server
```

This sends the latest commit to the server and runs `ops/server.sh` there, which:

1. creates `.env` with random passwords, once
2. picks an address for the admin panel that can't be guessed and writes it as `ADMIN_PATH`
3. builds the images, starts the containers and waits until they are healthy
4. gets the HTTPS certificate if there isn't one
5. installs the nginx config, and puts the old one back if the new one is invalid
6. opens the site once over HTTPS and prints both addresses

Create the admin account once:

```sh
ssh -t my-server 'cd /var/www/shakhzodtojiev.uz/src && docker compose --env-file ../.env exec django python manage.py createsuperuser'
```

## Updating

Pushing to GitHub doesn't change the live site. An update is always a separate step.

**On the server.** `src/` is a git checkout with a read-only deploy key.

1. Take a copy of the database, named after the new commit and readable only by root:

   ```sh
   cd /var/www/shakhzodtojiev.uz/src
   git fetch origin master
   docker compose --env-file ../.env exec -T db \
     pg_dump -U shakhzodtojiev -d shakhzodtojiev --format=custom \
     | sudo sh -c 'umask 077; cat > "$1"' _ \
       "../backups/oldin-$(git rev-parse --short origin/master)-$(date +%Y%m%d_%H%M%S).dump"
   ```

2. Update the code and run the script:

   ```sh
   git merge --ff-only origin/master
   bash ops/server.sh
   ```

3. Check both the site and its neighbours in a browser.

Migrations run by themselves when Django starts. The site can answer with 502 for a few seconds while its container is replaced.

**From a computer.** `./ops/deploy.sh my-server` also works. It replaces `src/` with a plain copy of your latest commit, so the git checkout on the server is gone afterwards and the steps above need a new clone. It doesn't take a database copy.

## Rolling back

```sh
cd /var/www/shakhzodtojiev.uz/src
git checkout <previous commit>
bash ops/server.sh
```

The previous version usually works with the newer database. If it doesn't, restore the `oldin-*` dump taken before the update as well. That loses everything written since then. To return to normal updates later, run `git checkout master` first.

## Backups

The `backup` container checks every hour whether today's copies exist.

| File in `backups/` | What | Kept |
| --- | --- | --- |
| `baza-<date>.dump` | The database | The last 14 |
| `rasmlar-<date>.tar.gz` | Uploaded pictures | The last 3 |
| `oldin-<commit>-<time>.dump` | The database before an update, made by hand | 14 days |

*Baza* is Uzbek for database, *rasmlar* for pictures and *oldin* for before. Each dump is checked after it's written. If there is no dump newer than 26 hours, the container shows as `unhealthy`.

All copies are on the same server as the site.

### Restoring

Restoring replaces the current content. Database:

```sh
cd /var/www/shakhzodtojiev.uz/src
sudo cat ../backups/baza-2026-12-24.dump | docker compose --env-file ../.env exec -T db \
  pg_restore -U shakhzodtojiev -d shakhzodtojiev --clean --if-exists
```

Pictures:

```sh
sudo cat ../backups/rasmlar-2026-12-24.tar.gz | docker compose --env-file ../.env exec -T django \
  tar -xzf - -C /app/media
```

## Settings

All settings are in `.env`. A change takes effect after `bash ops/server.sh`.

| Name | Meaning | Default |
| --- | --- | --- |
| `POSTGRES_PASSWORD` | Database password | Required |
| `DJANGO_SECRET_KEY` | Signs sessions, links and tokens. Changing it signs everyone out | Required |
| `DJANGO_ALLOWED_HOSTS` | Domains Django answers to | Local names only |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | Addresses the admin panel's forms may come from | Empty |
| `DJANGO_SECURE_COOKIES` | `1` with HTTPS, `0` without | `1` |
| `ADMIN_PATH` | The admin panel's address: lowercase letters, digits and hyphens | `admin` |
| `SITE_URL` | The site's address for links from the admin panel and in emails. Leave empty on the server | Empty |
| `GOOGLE_*`, `TELEGRAM_*`, `GITHUB_*` | `CLIENT_ID` and `CLIENT_SECRET` of each sign-in provider | Empty, method hidden |
| `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD` | Mail server | Empty, no email sent |
| `EMAIL_FROM` | Sender address | `EMAIL_HOST_USER` |
| `WEB_PORT`, `DJANGO_PORT` | Ports on the host. nginx expects the defaults | `3100`, `8100` |
| `BACKUP_DIR` | Where backups go | `./backups` |

The sign-in keys are easiest to set with `ops/kalitlar.sh`, see [Accounts and sign-in](accounts.md#adding-the-keys).

## Everyday commands

Run these in `/var/www/shakhzodtojiev.uz/src`:

```sh
docker compose --env-file ../.env ps                     # state of the containers
docker compose --env-file ../.env logs --tail 100 django # recent log lines
docker compose --env-file ../.env restart web            # restart one container
grep ADMIN_PATH ../.env                                  # the admin panel's address
```

The `tasks` container writes one line each time it asks GitHub: `docker compose --env-file ../.env logs tasks`.

## When something is wrong

| Sign | Where to look |
| --- | --- |
| 502 for more than a minute | `ps` and the logs of `web` and `django` |
| Pages say the content did not load | `django` and `db`: the site is up but can't reach its data |
| `backup` is `unhealthy` | Its log, and free disk space |
| A sign-in button is missing | The method has no keys in `.env`, or Django wasn't restarted |
| 429 Too Many Requests | A rate limit, see the [API reference](api.md#rate-limits) |
| Certificate errors | `sudo certbot renew --dry-run` |

## Netlify

The project was once built by Netlify. `netlify.toml` cancels every build there, because the site runs on its own server.
