# API reference

Base address: `http://django:8000/api/v1` inside Docker, `http://localhost:8100/api/v1` on your own computer. On the live server the API isn't reachable from outside: only the Next.js server calls it.

## Conventions

- Requests and answers are JSON. The avatar upload is the one exception (multipart).
- Signed-in requests carry `Authorization: Bearer <key>`. The key comes from sign-up or sign-in.
- The caller puts the visitor's address in `X-Forwarded-For`. Rate limits are counted per address.
- Content endpoints take `?lang=uz` (default) or `?lang=en`.

**Errors in accounts and comments** come as codes, one per field, with status 400:

```json
{ "errors": { "username": "taken", "password": "password_too_short" } }
```

`form` is used for errors that belong to no single field. Common codes: `required`, `blank`, `invalid`, `max_length`, `taken`, `wrong`, `too_large`.

| Status | Meaning |
| --- | --- |
| 400 | The input was refused, see `errors` |
| 401 | The key is missing, expired or no longer valid |
| 404 | Not found, not visible to you, or a method that isn't set up |
| 429 | Too many requests |

## Content

### `GET /site/`

Everything the home page needs. Optional `topic=<slug>` filters articles, news, discussions, courses, quizzes and projects.

Returns `profile`, `links`, `fields` (all topics), `topics` (only those with something published), up to 5 `articles`, up to 5 `news`, up to 5 `discussions`, up to 5 `courses`, up to 5 `programs`, up to 5 `tasks` (none with a topic), up to 5 `quizzes`, and all published `projects`.

### `GET /posts/`

A page of 12 posts. Parameters: `kind=article|news|discussion`, `topic`, `page`. Returns `items`, `topics`, `page`, `pages`.

Each item has `slug`, `kind`, `title`, `summary`, `cover`, `topics`, `minutes` (reading time), `lang` (the language the text is really in) and `published_at`. Community topics (`kind=discussion`) also have `comments` (how many show) and `active_at` (the latest comment, or the opening time), and the most recently active comes first.

### `GET /posts/<slug>/`

One post with its `body` (Markdown), `updated_at` and `draft`. A draft or a scheduled post returns 404 unless `preview=<token>` is given. The admin panel makes these tokens, and they work for 7 days.

`lesson` is `null`, or the article's place in its course: `course`, `number`, `total`, `article`, `previous`, `next`, `quiz` and `final` (the final quiz, only on the last lesson). Each link in it has `slug`, `title` and `lang`.

`labs` lists the article's Rust exercises in order, with `id`, `title`, `text`, `code`, `checks` (pairs of an expression and its answer), `output`, `hint`, `solution` and `lang`.

### `GET /quizzes/`

A page of 12 quizzes. Parameters: `topic`, `page`. Returns `items`, `topics`, `page`, `pages`. Each item has `slug`, `title`, `summary`, `topics`, `questions` (how many), `lang` and `published_at`.

### `GET /quizzes/<slug>/`

One quiz. `questions` is a list of `id`, `text` (Markdown) and `options`. It says nothing about which option is right. Drafts open with `preview=<token>`, as posts do. `lesson` is the same as in a post, for a quiz that belongs to a lesson. `program` is `null`, or the `slug`, `title` and `lang` of the open source program the quiz is about.

### `POST /quizzes/<slug>/check/`

Body: `{"answers": {"<question id>": <place of the option, from 0>}}`. Returns `score`, `total`, `saved` and, for each question, `id`, `correct` and `explanation`.

Without a key nothing is stored and `saved` is `null`. With a key the result is kept: `saved` is `first` on the first try and `again` later. The answers aren't stored, and neither is the result of a draft.

When a question has no valid answer, it returns 400 with `{"errors": {"<question id>": "missing"}}` and gives no right answers away.

### `GET /ranking/`

Up to 100 members who agreed to show their results, in `items`: `place`, `author` (as in comments), `points` and `quizzes`. `most` is how many points all the quizzes hold.

### `GET /courses/`

Every published course that has at least one published lesson, in `items`. Each has `slug`, `title`, `summary`, `topics`, `lessons` (how many are out), `lang` and `published_at`.

### `GET /courses/<slug>/`

One course. `lessons` is a list in order, with `slug`, `title`, `summary`, `minutes`, `lang`, `draft`, `quiz` and `labs` (how many exercises it has). `quiz` on the course itself is the final quiz. Drafts open with `preview=<token>` and list their unpublished lessons too.

### `GET /programs/`

A page of 12 open source programs. Parameters: `topic`, `page`. Returns `items`, `topics`, `page`, `pages`. Each item has `slug`, `title`, `summary`, `replaces`, `license`, `topics`, `lang` and `published_at`.

### `GET /programs/<slug>/`

One program, with `body` and `install` (Markdown), `cover`, `site_url`, `repo_url`, `tested_version`, `tested_at`, `quiz` (`slug`, `title`, `lang`, or `null`), `video_url`, `author` (`name` and `github` of a reader who wrote the page, or `null`), `updated_at` and `draft`. Drafts open with `preview=<token>`.

### `GET /tasks/`

Open tasks in other projects, in `items`: `id`, `kind`, `project`, `title`, `text`, `url`, `easy` and `lang`. `kind=translation|text|code|test` leaves only one kind. `kinds` lists the kinds that have tasks, `guide` is the address of the first contribution article or `null`.

### `POST /messages/`

The contact form: `name`, `contact`, `text`. Returns 201. Limit: 5 an hour.

### `GET /health/`

Returns `{"status": "ok"}` when the database answers.

## Signing up and in

Each of these returns `{"key": "..."}` on success. `device` is a short name for the list of devices.

| Endpoint | Body | Notes |
| --- | --- | --- |
| `POST /signup/` | `name`, `username`, `email` (optional), `password`, `device` | 201 |
| `POST /login/` | `login` (username or email), `password`, `device` | `form: wrong`, or `form: blocked` when the password was right |
| `POST /reset/` | `uid`, `token`, `password`, `device` | Sets a new password from an emailed link. `form: expired` if the link is no longer good |
| `POST /code/confirm/` | `flow`, `code`, `device` | Finishes sign-in by email. Adds `new: true` when an account was opened |

### `GET /options/`

Which sign-in methods have keys: `{"email": false, "google": true, "telegram": false, "github": true}`.

### `POST /forgot/`

`login`, `lang`. Always answers 202, whether or not the account exists. Sends a link that works for one hour.

### `POST /code/`

`email`, `lang`. Emails a six-digit code and returns `flow`, which the browser keeps in a cookie. 404 when mail isn't set up.

### `POST /providers/<name>/start/`

`name` is `google`, `telegram` or `github`. Returns `url` (where to send the visitor) and `flow` (a signed record for a cookie).

### `POST /providers/<name>/finish/`

`flow`, `state`, `code`, `device`. Returns `key` and `new` after a sign-in, or `linked` when the flow was started from settings.

### `GET /members/<username>/`

A public profile. Hidden and blocked members return 404. The email is never included.

### `GET /members/<username>/scores/`

The quiz results on a public profile: `items` with `slug`, `title`, `lang`, `first`, `best`, `total` and `last_at`, and `points`. 404 unless the member agreed to show them.

## Your own account

All of these need a key.

| Endpoint | What it does |
| --- | --- |
| `GET /me/` | The profile plus `email`, `staff`, `shown_name`, `has_password`, `identities` and `admin` (the panel's address, admins only) |
| `PATCH /me/` | Changes `name`, `work`, `city`, `about`, `website`, `telegram`, `github`, `public`, `ranked` |
| `GET /me/scores/` | Your quiz results, as above, and your `place` in the ranking or `null` |
| `DELETE /me/scores/` | Deletes all of them |
| `PUT /me/avatar/` | Multipart field `avatar`: JPEG, PNG or WebP up to 5 MB |
| `DELETE /me/avatar/` | Removes the avatar |
| `PATCH /me/account/` | Changes `username` and `email` (guarded) |
| `POST /me/password/` | Sets a new `password` and signs out other devices (guarded) |
| `POST /me/connect/<name>/` | Starts linking a provider, returns `url` and `flow` (guarded) |
| `DELETE /me/connect/<name>/` | Removes a sign-in method. `form: last` if it is the only way in (guarded) |
| `POST /me/code/`, `POST /me/code/confirm/` | Confirms your email with a code |
| `GET /me/sessions/` | The signed-in devices |
| `DELETE /me/sessions/` | Signs out every other device |
| `DELETE /me/sessions/<id>/` | Signs out one device |
| `POST /me/remove/` | Deletes the account. Refused for staff (guarded) |
| `POST /logout/` | Ends this session |

Guarded actions need the current password in `current`. An account without a password must have signed in within the last 15 minutes instead, otherwise the answer is `form: reauth`.

## Comments

### `GET /posts/<slug>/comments/`

Works for articles and community topics, news returns 404. No key is needed. Parameters: `page`, or `with=<comment id>` to get the page that holds a comment.

Returns `open`, `count`, `page`, `pages` and up to 20 `threads`, newest first. Each comment has `id`, `author`, `text`, `created_at`, `edited`, `mine`, `can_hide`, and each thread also has `replies` in the order they were written. `author` and `text` are `null` for a deleted or hidden comment that still has replies.

### `POST /posts/<slug>/comments/`

`text` (up to 2000 characters), optional `parent`. Returns 201. The same text sent again within 10 minutes is saved once.

Codes: `text: blank`, `text: max_length`, `form: closed` (comments are off), `form: gone` (the parent no longer shows), `form: full` (50 replies).

### `PATCH /comments/<id>/`, `DELETE /comments/<id>/`

Edit or delete your own comment. For an admin, `DELETE` on someone else's comment hides it.

## Pictures

`GET /media/<name>` (outside `/api/v1`) returns an uploaded picture, cached for a year. The site passes this address through to Django.

## Rate limits

Counted per visitor address, or per member on endpoints that need a key, unless noted. They are set in `DEFAULT_THROTTLE_RATES` in `backend/config/settings.py`.

| Action | Limit |
| --- | --- |
| Contact form | 5 an hour |
| Sign-up | 20 an hour |
| Sign-in | 20 a minute |
| Sign-in to one account | 15 an hour from one address, 200 an hour from everywhere |
| Password reset request | 10 an hour, and 5 an hour for one account |
| Setting a password from a link | 20 an hour |
| Asking for an email code | 20 an hour, and 5 an hour for one mailbox |
| Entering an email code | 30 an hour |
| Requests that send email | 40 a day from one address, 400 a day for the whole site |
| Starting or finishing a provider sign-in | 60 an hour |
| Guarded actions | 20 an hour |
| Avatar upload | 30 an hour |
| Checking quiz answers | 120 an hour |
| Writing, editing or deleting comments | 30 an hour |

nginx adds its own limits in front: 20 requests a second per address for the site, and 10 a minute for the admin panel's sign-in page.
