So far we've worked with one container. Real projects have more: the site, a database, sometimes a few others. In this lesson you'll move the notes to a PostgreSQL database and start both containers with one command.

That's what **Compose** is for: you describe your containers in one file and don't have to remember long `docker run` commands. It comes with Docker Desktop, and with the Linux command from lesson 1. Check that you have it:

```bash
docker compose version
```

Delete the container from the last lesson, so that it doesn't hold port 8000:

```bash
docker rm -f notes
```

## Connect the site to a database

Replace `app.py` in the `notes` folder with this:

```python
import psycopg
from flask import Flask, redirect, render_template_string, request

app = Flask(__name__)

PAGE = """
<!doctype html>
<title>Notes</title>
<h1>Notes</h1>
<form method="post">
  <input name="note" required autofocus>
  <button>Add</button>
</form>
<ul>{% for note in notes %}<li>{{ note }}</li>{% endfor %}</ul>
"""

with psycopg.connect() as db:
    db.execute("CREATE TABLE IF NOT EXISTS notes (id serial PRIMARY KEY, body text NOT NULL)")


@app.get("/")
def show():
    with psycopg.connect() as db:
        notes = [body for (body,) in db.execute("SELECT body FROM notes ORDER BY id")]
    return render_template_string(PAGE, notes=notes)


@app.post("/")
def add():
    with psycopg.connect() as db:
        db.execute("INSERT INTO notes (body) VALUES (%s)", [request.form["note"]])
    return redirect("/")
```

The site creates a table when it starts, then reads the notes from it and writes new ones to it. The code has neither the address of the database nor its password: `psycopg.connect()` takes them from environment variables, and we'll set those in the Compose file in a moment.

Add the library that talks to the database to `requirements.txt`:

```text
flask==3.1.3
psycopg[binary]==3.3.11
```

The `Dockerfile` stays the same.

## Keep the password apart

In the same folder, create a file called `.env` and make up a password of your own. Use only Latin letters and digits:

```text
POSTGRES_PASSWORD=yourownpassword
```

This file has been in `.dockerignore` since lesson 2, so it doesn't get into the image. If you keep the project in Git, add it to `.gitignore` too.

## Write the Compose file

The file is called `compose.yaml`:

```yaml
services:
  web:
    build: .
    ports:
      - "8000:8000"
    environment:
      PGHOST: db
      PGUSER: postgres
      PGPASSWORD: ${POSTGRES_PASSWORD:?}
    depends_on:
      db:
        condition: service_healthy

  db:
    image: postgres:18
    environment:
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD:?}
    volumes:
      - db-data:/var/lib/postgresql
    healthcheck:
      test: pg_isready -h 127.0.0.1 -U postgres
      interval: 2s
      timeout: 3s
      retries: 30

volumes:
  db-data:
```

There are two services under `services`: `web` and `db`. Each becomes a container of its own. Most of the lines are things you already know, only now they are in a file instead of a command:

| In the file | In `docker run` |
| --- | --- |
| `build: .` | `docker build` beforehand |
| `ports` | `-p` |
| `environment` | `-e` |
| `volumes` | `-v` |

Three new things are what makes Compose useful.

**The name of a service is its address.** Look at the line `PGHOST: db`. Compose puts the services on one network, where they find each other by name. `db` has no `ports`, so the database isn't open to the outside, while `web` can still reach it.

**`healthcheck` and `depends_on`.** A database needs a few seconds to get ready after it starts. `healthcheck` asks it "are you ready?" every two seconds, and `condition: service_healthy` makes `web` wait until the answer is yes.

**`${POSTGRES_PASSWORD:?}`.** Compose takes the value from `.env`. Because of `:?`, it refuses to start and shows an error when the password is missing.

## Start it

```bash
docker compose up -d --build
```

Compose downloads Postgres, builds the site, creates a network and a volume, waits for the database and starts the site. Open `http://localhost:8000` and write a few notes.

This is how you see what's going on:

```bash
docker compose ps
docker compose logs web
```

Have a look inside the database too:

```bash
docker compose exec db psql -U postgres -c "SELECT * FROM notes"
```

## Take it down and start it again

```bash
docker compose down
docker compose up -d
```

`down` deletes the containers and the network, but the volume stays. That's why your notes are still there.

To delete everything together with the data, add `-v`: `docker compose down -v`. Think before you use it, because the notes don't come back.

## Two common errors

- **`password authentication failed`**: you changed the password in `.env` later. Postgres reads it only the first time it starts, while the volume is still empty. Put the old password back. If you don't need the data, you can also run `docker compose down -v` and start over.
- **`Connection refused` with `localhost` as the address**: inside a container, `localhost` is the container itself, not your computer and not the database. `PGHOST` has to be the name of the service, which is `db`.

## Remember

- `compose.yaml` describes the whole project, and `docker compose up -d` starts it.
- Services find each other by name. The database doesn't need a port open to the outside.
- `down` doesn't touch the data, `down -v` deletes it.

In the next lesson you'll get the image ready for a real server: it will build faster and be safer.
