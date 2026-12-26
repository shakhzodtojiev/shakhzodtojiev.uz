In the last lesson you used a ready image. Now you'll build your own: a small notes site written in Python. This project stays with us until the end of the course.

You don't have to install Python on your computer, it will be inside the image. On Linux, remember to put `sudo` in front of the `docker` commands.

## The project

Make a folder called `notes` and create four files in it. The first is the site itself, `app.py`:

```python
from pathlib import Path

from flask import Flask, redirect, render_template_string, request

app = Flask(__name__)
NOTES = Path("data/notes.txt")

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


@app.get("/")
def show():
    notes = NOTES.read_text().splitlines() if NOTES.exists() else []
    return render_template_string(PAGE, notes=notes)


@app.post("/")
def add():
    NOTES.parent.mkdir(exist_ok=True)
    with NOTES.open("a") as file:
        file.write(request.form["note"] + "\n")
    return redirect("/")
```

You don't need to understand all of the code. It shows a page and adds each note you write to the file `data/notes.txt`.

The second is `requirements.txt`, which names the library we need:

```text
flask==3.1.3
```

## Write a Dockerfile

The third file is called `Dockerfile`, with no extension. It's the recipe for building the image:

```dockerfile
FROM python:3.14-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["flask", "run", "--host=0.0.0.0", "--port=8000"]
```

Docker follows it from top to bottom:

| Line | What it does |
| --- | --- |
| `FROM` | starts from a ready image that has Python in it |
| `WORKDIR` | sets the working folder inside the image |
| `COPY requirements.txt .` | copies the list of libraries into the image |
| `RUN` | runs a command during the build, here it installs Flask |
| `COPY . .` | copies the rest of the files |
| `CMD` | says what runs when a container starts |

Lesson 5 shows why the list of libraries is copied separately.

## Leave out what isn't needed

The fourth file is `.dockerignore`. What you list there stays out of the image:

```text
.git
.venv
.env
__pycache__
data
```

The most important one is `.env`, because passwords usually live in that file. Anyone who gets the image can open every file inside it.

## Build it

In the terminal, go into the `notes` folder and build:

```bash
docker build -t notes .
```

`-t notes` gives the image a name. The dot at the end means "take the files from this folder", so don't leave it out.

The finished image shows up in the list:

```bash
docker image ls notes
```

## Start it

```bash
docker run -d --name notes -p 8000:8000 notes
```

Here the first `notes` is the name of the container, and the last one is the name of the image. Open `http://localhost:8000` in your browser and write a few notes.

If it doesn't open, look at `docker logs notes`. You'll also see Flask's warning about a "development server" there. It's fine for learning, and lesson 5 replaces it with one made for real servers.

## Change the code

In `app.py`, change `<h1>Notes</h1>` to `<h1>My notes</h1>` and refresh the page. Nothing changed: the image still holds the old copy of the code.

Build the image again, delete the old container and start a new one:

```bash
docker build -t notes .
docker rm -f notes
docker run -d --name notes -p 8000:8000 notes
```

Now the new heading shows. The build finishes faster this time, because Docker remembers the steps that didn't change.

But your notes are gone: they were inside the old container. The next lesson fixes that.

## Two common errors

- **The container is running, but the page doesn't open.** Check that the `CMD` line has `--host=0.0.0.0`. Without it, Flask answers only requests that come from inside the container.
- **`failed to read dockerfile`**: you are in another folder, or the file has another name. It has to be exactly `Dockerfile`, not `Dockerfile.txt`.

## Remember

- A `Dockerfile` is a recipe, and `docker build` makes an image from it.
- `RUN` happens during the build, `CMD` when a container starts.
- When the code changes, you build the image again and start a new container.

In the next lesson the notes will survive even when the container is deleted.
