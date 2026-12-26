Here you start Vaultwarden on your own computer, then put it on a server with the same file. You need Docker installed. If Docker is new to you, read the [Docker course](/en/lessons/docker-from-zero) first.

### 1. Settings

Make a folder called `vaultwarden` and create a `.env` file in it:

```text
ADDRESS=localhost
SIGNUPS=true
```

`ADDRESS` is the address the vault opens at. `SIGNUPS` allows new accounts, and you turn it off in step 5.

### 2. The Compose file

Create `compose.yaml` in the same folder:

```yaml
services:
  vaultwarden:
    image: vaultwarden/server:1.38.0
    environment:
      DOMAIN: https://${ADDRESS:?}
      SIGNUPS_ALLOWED: ${SIGNUPS:?}
    volumes:
      - vault:/data
    restart: unless-stopped

  caddy:
    image: caddy:2
    command: caddy reverse-proxy --from ${ADDRESS:?} --to vaultwarden:80
    ports:
      - "127.0.0.1:443:443"
    volumes:
      - caddy-data:/data
    restart: unless-stopped

volumes:
  vault:
  caddy-data:
```

`vaultwarden` keeps the password vault. `caddy` provides HTTPS: without it Vaultwarden doesn't let you create an account, not even on your own computer. Because of `127.0.0.1`, you can open the vault only from this computer for now.

### 3. Start it

```bash
docker compose up -d
```

Open `https://localhost` in the browser. It warns you that the connection isn't private, because the certificate was made by the Caddy on your own computer. Here you can go on through "Advanced". **If another site shows such a warning, don't go on.**

### 4. Create an account

1. Press **Create account**, type your email and name, and press **Continue**. No mail comes at this step, the email is only your login.
2. Type the master password twice. It needs at least 12 characters. A long one made of several words is easy to remember.
3. Press **Create account**. When it offers the browser extension, choose **Add it later** and then **Skip to web app**. Close the welcome window with **Skip** too.

Now add your first password: press **Add**, choose **Login** and give it a name. The Generate password icon next to the password field suggests a new strong password, and **Use this password** puts it in. Press **Save** at the end.

### 5. Close sign-ups

When everyone has made their account, write `SIGNUPS=false` in `.env` and start it again:

```bash
docker compose up -d
```

The button for creating an account stays on the page, but a stranger can't sign up any more.

### Putting it on a server

To use it from your phone too, Vaultwarden has to run on a server that is always on, at your own domain. The [sixth Docker lesson](/en/articles/deploy-docker-compose-to-a-server) explains how to prepare the server and the domain. Create the same two files on the server and change two things:

- In `.env`, set `ADDRESS` to your domain, for example `vault.example.com`, and keep `SIGNUPS=true`.
- In `compose.yaml`, make the `ports` of `caddy` look like this:

```yaml
    ports:
      - "80:80"
      - "443:443"
```

After `docker compose up -d`, open the address: Caddy gets a real certificate and no warning shows. Create your account and **close sign-ups at once**, as in step 5.

Install the official Bitwarden app on your phone or in your browser. On its sign-in screen choose **self-hosted** as the server and type your domain with `https://`. When these steps were tested, Bitwarden's official command-line program connected to this server and read a password. The phone app wasn't tested separately.

### Backups

```bash
docker compose exec vaultwarden /vaultwarden backup
docker compose exec vaultwarden sh -c "tar -cz -f /tmp/vault.tar.gz -C /data --exclude='db.sqlite3*' --exclude=icon_cache . && rm /data/db_*.sqlite3"
docker compose cp vaultwarden:/tmp/vault.tar.gz .
```

The first command makes a clean copy of the database while it runs. The second packs it into one archive with the attached files, and the third brings the archive to your folder. Copy `vault.tar.gz`, `.env` and `compose.yaml` to another computer or disk.

To restore the backup in a new place, put all three files in one folder:

```bash
docker compose run --rm -v ./vault.tar.gz:/vault.tar.gz:ro --entrypoint sh vaultwarden -c "tar -xz -f /vault.tar.gz -C /data && mv /data/db_*.sqlite3 /data/db.sqlite3"
docker compose up -d
```

You sign in with your old master password. These commands are for an empty place: don't restore over a vault that is in use.

### Updating

Keep a program that holds passwords up to date. Make a backup first, look up the new number in the [list of releases](https://github.com/dani-garcia/vaultwarden/releases) and write it in `compose.yaml` in place of `1.38.0`. Then:

```bash
docker compose up -d
```

### Removing it

`docker compose down` removes the containers and the vault stays. `docker compose down -v` **deletes all the passwords too**, so use it only when you're done trying it.
