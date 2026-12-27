# Changelog

Dates are when the change reached the repository.

## 2026-12-27

**Rust course and exercises**
- An article can have Rust exercises: the visitor writes code in the page, runs it and has it checked, with a hint and a solution to open. Their code and progress stay in their own browser.
- When the code doesn't compile, the message shows only lines the visitor wrote, also when the exercise is being checked.
- The code runs on the Rust Playground, straight from the visitor's browser, and never on this server. The privacy page says so.
- The course "Rust from zero" in `content/lessons`: six lessons with 18 exercises, a quiz after each and a final quiz, in both languages.
- `ops/check-lessons.mts` checks every exercise and code sample with the Rust compiler, and GitHub runs it on every push.
- The first lesson of a course can create the course, and the last one can bring its final quiz.

**Contributing**
- `/contribute` and `/en/contribute`: open tasks in other people's open source projects for someone who knows Uzbek, with a filter by kind. The list has 28.
- A new `tasks` container asks GitHub four times a day whether they are still open, and collects new ones for the owner to look through.
- A guide to the first contribution, with a quiz. Articles can now be published from `content/articles` with `ops/add-article.sh`.
- Readers can write a page about a program: `CONTRIBUTING.md`, a template in `content/open-source/_template`, issue and pull request forms. The writer's name shows on the page, and GitHub checks the files on every pull request.

**Quiz results and the ranking**
- A signed-in member's first and best result in each quiz is kept and shows on their own profile. The answers aren't stored, and visitors without an account leave nothing.
- `/ranking` and `/en/ranking` count right answers on the first try. Members join by choice, and can leave or delete their results in settings.
- Signing in from a quiz leads back to it. The privacy page says what is new.

**Open source programs**
- `/open-source` and `/en/open-source`: a page for each program, with what it does, which paid programs it takes the place of, tested installation steps, a quiz and a place for a video lesson.
- The owner adds programs in the admin panel, or as files in `content/open-source` with `ops/add-program.sh`. The section shows on the site once the first program is published.
- A quiz that belongs to a program leads back to it.
- The first pages are about Nextcloud and Vaultwarden.

**Lessons**
- `/lessons` and `/en/lessons`: courses made of articles in a set order. A lesson shows its place in the course, its quiz and the way to the next lesson.
- A lesson's quiz leads back to the lesson and on to the next one. A course can end with a final quiz.
- The owner puts a course together on one page of the admin panel. The section shows on the site once a course has a published lesson.
- The Docker course has all six lessons, from the first container to a server.
- A lesson and its quiz can be written as files in `content/lessons` and published with `ops/add-lesson.sh`.

**Addresses**
- Articles, quizzes and courses have English addresses that name the subject. The old ones redirect to them.
- A new address is made from the English title when there is one.

## 2026-12-26

**Quizzes**
- `/quizzes` and `/en/quizzes`: visitors answer questions and see the result at once, with the right answers and explanations. No account is needed and answers aren't stored.
- The owner writes a quiz and its questions on one page of the admin panel. The section shows on the site once the first quiz is published.

**Also**
- Pillow, the picture library, moved from 12.3 to 13.0. The older version has a memory flaw (CVE-2026-112403) that a crafted JPEG uploaded as a profile picture could reach.
- The code is under the MIT License. The owner's photo and texts are not.
- Deployment commands use a neutral server name.
- GitHub builds the project and runs the tests on every push and pull request.

## 2026-12-25

**Community**
- `/community` and `/en/community`: the owner opens topics, members discuss them in comments.
- Topics have their own section in the admin panel, and a place on the home page.

**Addresses**
- Page addresses use English words in both languages: `/articles` and `/en/articles`. The old Uzbek ones redirect to them.

**Also**
- English documentation for the whole project. Code comments and script messages are in English too.
- Netlify no longer builds this repository.
- Reserved usernames can be taken by the site owner, and look taken to everyone else.
- The last English texts in the admin panel are translated to Uzbek.

## 2026-12-24

**Privacy page**
- `/privacy` and `/en/privacy` explain what the site stores and how to delete it.
- Database copies made before an update are deleted after 14 days.
- An update also recreates the backup container, so it picks up script changes.

**Google sign-in and the Uzbek admin panel**
- Sign-in with Google, without asking for the email address.
- More than 270 admin texts translated to Uzbek.
- The panel's first page counts new comments and unread messages.

**Comments**
- Members write, reply to, edit and delete comments under articles.
- Admins hide comments from the site or the panel and close comments on an article.

**Accounts**
- Sign-up, sign-in, profiles, photos and settings.
- Sign-in with Telegram, GitHub and email codes, once their keys are set.
- A list of signed-in devices, password reset and account deletion.
- Member management in the admin panel.
- `ops/kalitlar.sh` sets the sign-in keys on the server.

**Admin panel address**
- The panel moved from `/admin/` to an address set on the server.

**Portfolio**
- Articles and news in Markdown, with drafts, preview links and scheduled publishing.
- Topics, project list, picture uploads, RSS feed and sitemap.
- Uploaded pictures are part of the daily backup.

**Design**
- Light and dark looks with a switch, in graphite and yellow.

**Server**
- Docker Compose deployment behind nginx with HTTPS, security headers and rate limits.
- Daily database backups kept for 14 days.

**Rebuild**
- The site rebuilt from scratch with Next.js, Django and PostgreSQL in Docker, in Uzbek and English.

## 2025-07-08

- First version.
