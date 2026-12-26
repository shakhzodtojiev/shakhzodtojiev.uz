The project works on your computer. In this last lesson you'll put it on a server, open it over HTTPS, and learn how to update it and back it up.

You need:

- the `notes` folder from lesson 5;
- a Linux server on the internet that you can reach with `ssh`, with Docker installed by the [official guide](https://docs.docker.com/engine/install/);
- a domain that points to this server, such as `notes.example.com`;
- a [Docker Hub](https://hub.docker.com/) account, which is free.

If the server already runs another site, use a different one for this exercise: ports 80 and 443 have to be free.

In the commands below, write your Docker Hub name in place of `yourname`, your server in place of `user@server`, and your domain in place of `notes.example.com`.

## Send the image to a registry

The server shouldn't build the image itself: it would need your code, and building takes up memory. We build the image once and put it in a **registry**, a store for images, and the server takes it from there. The best known one is Docker Hub, which is also where `nginx` and `postgres` came from.

Run this in the `notes` folder:

```bash
docker login
docker build --platform linux/amd64 -t yourname/notes:1.0 .
docker push yourname/notes:1.0
```

- `yourname/notes` says where the image goes, and `1.0` is its version. Give every update a new number, so that it's easy to go back.
- `--platform linux/amd64` builds an image that fits most servers. Newer Macs have a different processor, so an image built without this may not run on the server. If your server is ARM, write `linux/arm64`.

An image sent to Docker Hub is usually public, and anyone can download it together with your code. If you need a private one, first create a private repository called `notes` on the website. A free account includes one. Then you also run `docker login` once on the server.

## A Compose file for the server

On your computer, create a file called `compose.server.yaml`:

```yaml
services:
  web:
    image: yourname/notes:1.0
    restart: unless-stopped
    environment:
      PGHOST: db
      PGUSER: postgres
      PGPASSWORD: ${POSTGRES_PASSWORD:?}
    depends_on:
      db:
        condition: service_healthy

  db:
    image: postgres:18
    restart: unless-stopped
    environment:
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD:?}
    volumes:
      - db-data:/var/lib/postgresql
    healthcheck:
      test: pg_isready -h 127.0.0.1 -U postgres
      interval: 2s
      timeout: 3s
      retries: 30

  caddy:
    image: caddy:2
    restart: unless-stopped
    command: caddy reverse-proxy --from notes.example.com --to web:8000
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - caddy-data:/data

volumes:
  db-data:
  caddy-data:
```

It differs from the file in lesson 4 in four ways:

- `image` in place of `build: .`: the server takes a finished image.
- `restart: unless-stopped`: if the program crashes or the server restarts, Docker starts the container again.
- `web` has no `ports`: visitors reach it through `caddy`, not directly.
- There is a web server called `caddy`. It gets an HTTPS certificate, renews it and passes requests on to `web`, all by itself.

If you use `ufw` on the server, keep in mind that its rules don't apply to the ports Docker opens under `ports`. So list only what everyone should be able to reach there.

## Start it on the server

First send the file to the server from your computer:

```bash
ssh user@server mkdir -p notes
scp compose.server.yaml user@server:notes/compose.yaml
```

Then log in to the server:

```bash
ssh user@server
```

On the server, go to the `notes` folder, create a random password and start everything. You may need `sudo` in front of the `docker` commands:

```bash
cd notes
(umask 077 && echo "POSTGRES_PASSWORD=$(openssl rand -hex 24)" > .env)
docker compose up -d
docker compose ps
```

Thanks to `umask 077`, only you can read the `.env` file.

After a minute, open `https://notes.example.com` in your browser. If it doesn't open, look at `docker compose logs caddy`.

This site has no password: anyone who knows the address can read and write notes. Don't write anything private, and take the site down with `docker compose down` when you're done with the exercise.

## Update it

You changed the code. Build the new version on your computer and send it:

```bash
docker build --platform linux/amd64 -t yourname/notes:1.1 .
docker push yourname/notes:1.1
```

Change `1.0` to `1.1` in `compose.server.yaml`, send the file to the server again, and run this on the server:

```bash
docker compose pull web
docker compose up -d
```

Compose replaces only the container that changed, and the database keeps running. If the new version has a bug, change the number back to `1.0` and run `docker compose up -d` again.

## Make a backup

A volume isn't a backup: if the server's disk fails, the volume is gone too. This is how you make a copy of the database on the server:

```bash
docker compose exec -T db pg_dump -U postgres -Fc postgres > notes.dump
```

Bring it to your own computer:

```bash
scp user@server:notes/notes.dump .
```

And this is the command that restores it. It puts the tables back to how they were in the copy, and anything written after the copy is deleted:

```bash
docker compose exec -T db pg_restore -U postgres -d postgres --clean --if-exists < notes.dump
```

Try restoring once. You can't rely on a backup that was never tested.

## Two common errors

- **`exec format error`** or **`no matching manifest`**: the image was built for another processor. Build it again with `--platform`.
- **The site doesn't open over HTTPS**: the domain doesn't point to the server yet, or ports 80 and 443 are closed in your provider's settings. Getting a certificate needs both.

## Remember

- You build the image in one place and put it in a registry, and the server takes it ready-made.
- Give each version its own number, so that going back is easy.
- Back up the database regularly and keep the copy somewhere else.

Congratulations, you took a small site from nothing to a server. Now see how much you know in the course's final quiz.
