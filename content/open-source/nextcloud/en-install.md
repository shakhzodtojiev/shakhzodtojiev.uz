Here you start Nextcloud on your own computer, then see how to put it on a server. You need Docker installed. If Docker is new to you, read the [Docker course](/en/lessons/docker-from-zero) first.

### 1. A folder and a password

Make a folder called `nextcloud` and create a `.env` file in it. Make up your own password, with Latin letters and digits only:

```text
DB_PASSWORD=yourownpassword
```

This is the database's password. You don't give it to anyone, and you don't type it in the browser either.

### 2. The Compose file

Create `compose.yaml` in the same folder:

```yaml
services:
  db:
    image: postgres:18
    environment:
      POSTGRES_DB: nextcloud
      POSTGRES_USER: nextcloud
      POSTGRES_PASSWORD: ${DB_PASSWORD:?}
    volumes:
      - db-data:/var/lib/postgresql
    healthcheck:
      test: pg_isready -h 127.0.0.1 -U nextcloud
      interval: 2s
      timeout: 3s
      retries: 30
    restart: unless-stopped

  app:
    image: nextcloud:35-apache
    ports:
      - "127.0.0.1:8080:80"
    environment:
      POSTGRES_HOST: db
      POSTGRES_DB: nextcloud
      POSTGRES_USER: nextcloud
      POSTGRES_PASSWORD: ${DB_PASSWORD:?}
    volumes:
      - files:/var/www/html
    depends_on:
      db:
        condition: service_healthy
    restart: unless-stopped

volumes:
  db-data:
  files:
```

There are two services: `db` keeps the information about the files, and `app` keeps the files themselves. Both store their data in volumes, so it stays even when the container is gone. Because of `127.0.0.1`, you can open Nextcloud only from this computer for now.

### 3. Start it

```bash
docker compose up -d
```

The first time, the images are downloaded, and they are large. Then open `http://localhost:8080` in the browser. If the page doesn't open at once, wait half a minute and refresh.

### 4. Create your account

Type a name and a strong password for yourself and press **Install**. This becomes the administrator account. Leave the database fields alone, they are filled in from `compose.yaml`.

The next page offers apps such as a calendar and mail. Press **Skip** for now, you can add them later.

### 5. Share your first file

1. Open the files page: `http://localhost:8080/index.php/apps/files`. Close the welcome window if it shows.
2. Press **New** and **Upload files**, and pick a file.
3. Press the person icon in the file's row, find **Create public link** in the panel on the right and press the `+` next to it.

The link is copied. Open it in a private browser window: the file shows without signing in.

### Putting it on a server

To open it from your phone too, Nextcloud has to run on a server that is always on, with a domain and HTTPS. The [sixth Docker lesson](/en/articles/deploy-docker-compose-to-a-server) explains how to set up the server, the domain and Caddy. Create the same two files on the server and change three things in `compose.yaml`, with your own domain in place of `cloud.example.com`.

Remove `ports` from `app` and add three lines to its `environment`:

```yaml
      NEXTCLOUD_TRUSTED_DOMAINS: cloud.example.com
      OVERWRITEPROTOCOL: https
      TRUSTED_PROXIES: 172.16.0.0/12
```

Add `caddy` to `services`:

```yaml
  caddy:
    image: caddy:2
    command: caddy reverse-proxy --from cloud.example.com --to app:80
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - caddy-data:/data
    restart: unless-stopped
```

Write `caddy-data:` in the `volumes` list at the end and run `docker compose up -d`.

**Create your account right away.** Until you do, anyone who opens the address can become the administrator. After that, install the official Nextcloud app on your phone and sign in with this address.

### Backups

A backup has two parts: the database and the files. To keep them in step, first put Nextcloud into maintenance mode. The commands are for a Linux or macOS terminal, on Windows run them inside WSL:

```bash
docker compose exec -u www-data app php occ maintenance:mode --on
docker compose exec -T db pg_dumpall -U nextcloud > nextcloud.sql
docker compose exec -T app tar -cz -C /var/www/html . > nextcloud-files.tar.gz
docker compose exec -u www-data app php occ maintenance:mode --off
```

Copy both files and `.env` to another computer or disk. They hold your passwords too, so don't leave them in a public place.

Why `pg_dumpall` and not `pg_dump`? During installation Nextcloud makes a separate database user for itself. `pg_dump` leaves that user out, so the restored Nextcloud can't connect to the database. When these steps were tested, the Nextcloud restored from a `pg_dump` copy didn't open.

To restore the backup in a new place, put `compose.yaml`, `.env` and both backup files in one folder:

```bash
docker compose up -d --wait db
docker compose exec -T db psql -q -U nextcloud -d postgres < nextcloud.sql
docker compose run --rm -T --no-deps --entrypoint tar app -xz -C /var/www/html < nextcloud-files.tar.gz
docker compose up -d
docker compose exec -u www-data app php occ maintenance:mode --off
```

The second command prints two errors saying that the `nextcloud` user and database already exist. That's expected, and the rest is restored.

### Updating

Make a backup first. Then this gets the fixes for version 35:

```bash
docker compose pull
docker compose up -d
```

To move to the next major version, change `35` to `36` in `compose.yaml` and run the same two commands. Go one at a time: you can't jump from 35 to 37. Leave the database's `postgres:18` as it is, changing that number is a separate job.

### Removing it

`docker compose down` removes the containers and your files stay. When you're done trying it and want everything gone, run `docker compose down -v`: it **deletes the files too**.
