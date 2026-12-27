# Data model

PostgreSQL 18, managed by Django migrations. Users are Django's own `auth_user` table. Everything else is below.

Fields ending in `_uz` and `_en` hold the two languages. The API returns the Uzbek text when the English one is empty.

```mermaid
erDiagram
  USER ||--|| MEMBER : has
  USER ||--o{ SESSION : "is signed in on"
  USER ||--o{ IDENTITY : "signs in with"
  USER ||--o{ COMMENT : writes
  POST ||--o{ COMMENT : has
  COMMENT ||--o{ COMMENT : "is answered by"
  POST }o--o{ TOPIC : "is about"
  QUIZ ||--o{ QUESTION : has
  QUIZ }o--o{ TOPIC : "is about"
  COURSE ||--o{ LESSON : has
  COURSE }o--o{ TOPIC : "is about"
  COURSE }o--o| QUIZ : "ends with"
  LESSON |o--|| POST : "is written in"
  POST ||--o{ LAB : "is practised in"
  LESSON |o--o| QUIZ : "is checked by"
  PROJECT }o--o{ TOPIC : "is about"
```

## `portfolio`

**Profile**: the home page text. There is always exactly one row (`id = 1`, enforced by the database). Holds the name, the large headline, job title, short introduction, about text and a photo.

**Link**: social and contact links, with a label, address and position.

**Topic**: a subject such as Cloud or AI, used to filter articles and projects. Has a name, a `slug` for the address and a position.

**Project**

| Field | Notes |
| --- | --- |
| `name`, `summary`, `description` | Summary up to 120 characters, description up to 1200 |
| `stack` | List of technologies (a PostgreSQL array) |
| `topics` | Any number of topics |
| `status` | `live`, `open` (open source) or `building` |
| `repo_url`, `live_url` | Both optional |
| `position`, `published` | Order on the page, and whether it shows at all |

**Post**: an article, a news item or a community topic.

| Field | Notes |
| --- | --- |
| `kind` | `article`, `news` or `discussion` |
| `title`, `summary`, `body` | The body is Markdown |
| `slug` | Made from the English title when left empty, or from the Uzbek one without a translation. Always unique |
| `topics`, `cover` | Optional |
| `published`, `published_at` | It shows when `published` is on and the time has come |
| `comments_open` | Turning it off keeps old comments and refuses new ones |

**Discussion**: the same table as Post, limited to `kind = discussion`. It exists only to give the community its own section in the admin panel (a Django proxy model).

**Image**: a picture used inside an article. The admin panel gives the Markdown line to paste.

**Message**: a message from the contact form, with a name, a contact, the text and an `is_read` mark.

Every picture field also stores its width and height, so pages don't jump while loading.

## `accounts`

**Member**: one per user, created automatically. Name, avatar, job, city, about, website, Telegram and GitHub handles, `public` (whether the profile is visible) and `seen_at`. Profiles of admins start hidden, and so do profiles created through a provider or an email code.

**Session**: one signed-in device.

| Field | Notes |
| --- | --- |
| `key_hash` | SHA-256 of the session key. The key itself is never stored |
| `password_mark` | Derived from the password hash, so a password change ends the session |
| `device` | For example "Chrome, Mac" |
| `created_at`, `seen_at` | A session ends after 60 days without a visit |

**Identity**: a way to sign in besides the password: `google`, `telegram`, `github` or `email`. `subject` is the provider's own ID for the person (or the email address). One subject belongs to one user, and a user has at most one identity per provider.

**EmailCode**: a six-digit code sent by email. Only its hash is stored. It lives for 10 minutes and allows five tries. `user` is empty for a sign-in and set when a member confirms their email.

## `quizzes`

**Quiz**: a title, summary, topics, address and publishing time, the same fields as a post (both extend `Entry` in `portfolio`). It shows only when it has at least one question.

**Question**

| Field | Notes |
| --- | --- |
| `text` | Markdown, up to 2000 characters |
| `options` | One answer per line, 2 to 8. The right one starts with `*` in the Uzbek field. The API removes the star |
| `explanation` | Optional, returned only with the result |
| `position` | Order inside the quiz |

**Score**: one member's result in one quiz. The answers themselves aren't stored, and visitors without an account leave nothing.

| Field | Notes |
| --- | --- |
| `user`, `quiz` | One row for each pair |
| `first` | Right answers on the first try. This is what the ranking counts |
| `best` | The best result so far |
| `total` | How many questions the quiz had. When that changes, `best` starts over |
| `tries`, `first_at`, `last_at` | How many times, and when |

`Member.ranked` says whether others may see these results. It is off until the member turns it on.

## `courses`

**Course**: a title, summary, topics, address and publishing time, the same fields as a post, and an optional final `quiz`. It shows only when at least one of its lessons is published.

**Lesson**

| Field | Notes |
| --- | --- |
| `course` | The course it belongs to |
| `post` | The article with the text. An article can be one lesson only |
| `quiz` | Optional. A quiz can belong to one lesson only |
| `position` | Order inside the course |

These relations are kept by Django, not by PostgreSQL cascades. After a rollback to a version without courses, an article or quiz used in a lesson can be edited but not deleted.

## `labs`

**Lab**: a Rust exercise under an article.

| Field | Notes |
| --- | --- |
| `post` | The article. Its exercises go away with it, inside PostgreSQL |
| `position` | Order under the article |
| `title_*`, `text_*`, `hint_*` | The task in Markdown, and an optional hint |
| `code`, `solution` | What the visitor starts from, and what opens when they ask |
| `checks` | One per line: `double(4) => 8` |
| `output` | What the program has to print. Exactly one of `checks` and `output` is filled in |

What visitors write is never stored here.

## `opensource`

**Program**: a title, summary, topics, address and publishing time, the same fields as a post, and an optional picture.

| Field | Notes |
| --- | --- |
| `replaces` | Paid or closed programs it can take the place of |
| `license`, `site_url`, `repo_url` | Facts about the program |
| `body`, `install` | The introduction and the installation steps, Markdown |
| `tested_version`, `tested_at` | The version the steps were tried on, and the day. Filled in together |
| `quiz` | Optional. A quiz can belong to one program only |
| `video_url` | Optional link to a video lesson |
| `author_name`, `author_github` | A reader who wrote the page. Empty means the owner did |

## `contribute`

**Task**: an open task in someone else's project.

| Field | Notes |
| --- | --- |
| `state` | `found`, `shown` or `skipped`, see the [admin guide](admin-guide.md#open-tasks) |
| `kind` | `translation`, `text`, `code` or `test` |
| `project`, `title`, `text` | The project's name, what to do, and a short note |
| `url` | Unique. A GitHub issue is recognized by its address |
| `easy` | The browser is enough |
| `open`, `checked_at` | What GitHub said, and when. Always open for other addresses |
| `found_title` | The title on GitHub, for the owner only |

## `comments`

**Comment**

| Field | Notes |
| --- | --- |
| `post`, `user` | The article or community topic, and the author |
| `parent` | Set for a reply. Replies can't be replied to |
| `text` | Up to 2000 characters. Empty means deleted, see below |
| `hidden` | Hidden by an admin |
| `reviewed` | A mark for admins only, separates new comments from seen ones |
| `created_at`, `edited_at` | |

A comment shows on the site when it has text, isn't hidden and its author isn't blocked.

## What happens on deletion

| Deleted | Result |
| --- | --- |
| A comment without replies | The row is removed |
| A comment with replies | Its text and author are erased, an empty place stays so the replies keep their context |
| An account | Its profile, avatar file, sessions, sign-in methods, quiz results and comments go. Other people's replies stay |
| An article | Its comments and exercises go with it, and it leaves its course |
| A quiz | Its questions and results go with it. The lesson, course or program that used it stays, without a quiz |
| A course | Its lessons are removed from it. The articles and quizzes stay |
| A replaced or removed avatar | The old file is deleted from disk |
