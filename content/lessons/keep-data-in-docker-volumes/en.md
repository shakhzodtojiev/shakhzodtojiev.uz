In the last lesson your notes were gone as soon as you started a new container. In this one you'll keep them outside the container, so they stay even when you delete it.

You need the `notes` folder and the image of the same name from lesson 2. If the image is gone, run `docker build -t notes .` in the folder.

## Where the files are

Every container has a file system of its own. The site writes to `/app/data/notes.txt`, and that file is inside this one container. `docker stop` doesn't touch it, but `docker rm` deletes it together with the container.

You replace the container every time the code changes, so the data has to live somewhere else. In Docker that place is called a **volume**: Docker creates it and keeps it apart from the containers.

## Attach a volume

Delete the old container and start a new one with a volume:

```bash
docker rm -f notes
docker run -d --name notes -p 8000:8000 -v notes-data:/app/data notes
```

The new part is `-v notes-data:/app/data`. On the left is the name of the volume, on the right is the folder it appears as inside the container. There was no `notes-data` yet, so Docker created it.

Open `http://localhost:8000` and write a few notes. Then delete the container and start it again:

```bash
docker rm -f notes
docker run -d --name notes -p 8000:8000 -v notes-data:/app/data notes
```

Refresh the page: your notes are still there. The container is new, the folder is the same.

## Look at your volumes

```bash
docker volume ls
docker volume inspect notes-data
```

The first command lists all volumes. The second tells you more about one of them, such as when it was created and where it is on the disk.

## While you write code: attach your own folder

In lesson 2 we built the image again for every change. That's slow while you're writing code. The left side of `-v` can also be a folder on your computer instead of a volume name. This is called a **bind mount**.

Run this inside the `notes` folder. On Windows, use PowerShell:

```bash
docker rm -f notes
docker run --rm -it --name notes -p 8000:8000 -v "$(pwd)":/app -v notes-data:/app/data notes flask run --host=0.0.0.0 --port=8000 --debug
```

Three things are new here:

- `-v "$(pwd)":/app` attaches the folder you are in to the container. The site now uses the `app.py` on your computer, not the copy in the image.
- A command written after the image name runs instead of `CMD`. With `--debug`, Flask notices when the code changes and restarts itself.
- `--rm` deletes the container once it stops, and `-it` connects it to your terminal.

Change the heading in `app.py`, save it and refresh the page. The change shows right away, with nothing to build. Press `Ctrl+C` to stop.

`--debug` is only for your own computer. Don't turn it on on a server: when there is an error, it shows your code to strangers.

## Which one to choose

| | Volume | Bind mount |
| --- | --- | --- |
| On the left side | a name: `notes-data` | a folder: `"$(pwd)"` |
| Where it is | in a place Docker manages | in the folder you named |
| Good for | databases, uploaded files | writing code, passing in a settings file |

## Delete the volume

A volume isn't deleted with its container. You delete it separately, and your notes don't come back after this command:

```bash
docker volume rm notes-data
```

In the next lesson the notes move from a file to a PostgreSQL database, so you won't need this volume any more.

## Two common errors

- **The volume is attached, but the data isn't there.** The name may have a typo. If you write `-v note-data:/app/data`, Docker doesn't warn you, it creates a new empty volume. Look at `docker volume ls`.
- **`volume is in use`**: some container still holds the volume, and it may be a stopped one. Find it with `docker ps -a` and delete that container first.

## Remember

- Treat a container as something you can delete at any time, and keep the data you need in a volume.
- `docker rm` doesn't touch volumes, `docker volume rm` deletes the data for good.
- A bind mount for writing code, a volume for data.

In the next lesson you'll put PostgreSQL next to the site and start both with one command.
