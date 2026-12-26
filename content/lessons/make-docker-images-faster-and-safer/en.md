Your image works, but it's too early to put it on a real server: it has a server made for learning inside, and everything runs as `root`. In this lesson you'll fix both, and find out why an image sometimes builds slowly and sometimes in a moment.

You need the `notes` folder from lesson 4.

## Layers and the cache

Each step in a Dockerfile leaves a **layer**, and the image is made of these layers. Docker keeps finished layers. When you build again and a step hasn't changed, it takes the finished one. This is called the **cache**.

See it for yourself. Build once, then change the heading in `app.py` and build again:

```bash
docker compose build
```

The second time, the step that installs the libraries has the word `CACHED` next to it: it didn't run again.

When one step changes, every step after it runs again too. That's the reason we copied `requirements.txt` separately in lesson 2:

```dockerfile
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
```

If `COPY . .` was the first line, changing a single letter would install every library from the start. The rule is simple: what rarely changes goes to the top, what changes often goes to the bottom.

## Use a real server

`flask run` is only for learning and for writing code. On a real server we use **gunicorn** in its place. Add it to `requirements.txt`:

```text
flask==3.1.3
psycopg[binary]==3.3.11
gunicorn==27.0.1
```

## The new Dockerfile

Replace the whole `Dockerfile` with this:

```dockerfile
FROM python:3.14 AS build
RUN python -m venv /venv
COPY requirements.txt .
RUN /venv/bin/pip install --no-cache-dir -r requirements.txt

FROM python:3.14-slim
WORKDIR /app
RUN useradd --create-home app
ENV PATH="/venv/bin:$PATH"
COPY --from=build /venv /venv
COPY . .
USER app
CMD ["gunicorn", "--bind=0.0.0.0:8000", "--threads=4", "app:app"]
```

**Two stages.** There are two `FROM` lines in the file. The first stage installs the libraries into the folder `/venv`, using the full `python:3.14` image. That one has a compiler and other tools, and some libraries can't be installed without them. The second stage starts from the small `slim` image and takes only `/venv` from the first. The finished image comes from the second stage, and the tools don't get into it.

**An ordinary user.** `useradd` creates a user called `app`, and everything after `USER app` runs as that user. If someone finds a hole in the site and breaks in, they don't become `root` and can't change the files in the image.

**`app:app`** means the variable `app` in the file `app.py`. With `--threads=4` the site can answer four requests at the same time.

## Start it

```bash
docker compose up -d --build
docker compose exec web id
docker compose logs web
```

The answer to `id` says `app`, not `root`. The warning about a "development server" is gone from the logs too.

See what the two stages did to the size as well. `--target build` builds only the first stage:

```bash
docker build --target build -t notes-build .
docker image ls "notes-*"
```

`notes-build`, with the tools in it, is larger than a gigabyte, and `notes-web`, which runs your site, is several times smaller. You don't need `notes-build` any more, so you can delete it with `docker rmi notes-build`.

## When the build needs a password

Some libraries live on a private server, and `pip install` asks for a password. Don't pass it with `ENV`, `ARG` or `COPY`: it stays inside the image, and anyone who gets the image can find it.

There is a **build secret** for this. The file is visible during one step only and isn't written to any layer. For example, `pip` can read a password from a `.netrc` file:

```dockerfile
RUN --mount=type=secret,id=netrc,target=/root/.netrc \
    /venv/bin/pip install --no-cache-dir -r requirements.txt
```

You hand over the file itself when you build:

```bash
docker build --secret id=netrc,src=$HOME/.netrc -t notes .
```

Our project doesn't need this, so leave the Dockerfile as it is.

## Two common errors

- **`Permission denied`**: the program runs as `app`, but the folder belongs to `root`. If your program writes to a folder, change its owner before `USER app`: `RUN mkdir data && chown app data`. Our data is in the database, so we didn't need it.
- **Everything is installed from the start every time**: `COPY . .` comes before the step that installs the libraries. Move it down.

## Remember

- Steps that rarely change go to the top, the code goes to the bottom.
- The build tools stay in the first stage, and only what's needed moves to the finished image.
- Don't run the program as `root`, and keep passwords out of the image.

In the next lesson, the last one, you'll put this project on a server.
