# Admin guide

The admin panel is in Uzbek. This guide gives the Uzbek name of each section with its English meaning.

## Opening it

On your own computer the panel is at http://localhost:8100/admin/. On the server its address is the `ADMIN_PATH` value in `.env`, and `/admin/` returns 404. When you are signed in to the site as an admin, the settings page links to it.

Sign in with your username or email and your password. The panel has its own sign-in: being signed in on the site doesn't open the panel, and the other way round.

The first page of the panel shows how many new comments and unread messages are waiting.

## Sections

| Section | Meaning | What you do there |
| --- | --- | --- |
| Bosh sahifa | Home page | Headline, introduction, about text and photo |
| Maqola va yangiliklar | Articles and news | Write, preview and publish |
| Hamjamiyat | Community | Open topics for discussion |
| Kurslar | Courses | Put articles in order as lessons |
| Testlar | Quizzes | Write quizzes for visitors |
| Mashqlar | Exercises | Add Rust exercises to an article |
| Test natijalari | Quiz results | See members' results, delete one |
| Topshiriqlar | Open tasks | Choose which tasks show on the Contribute page |
| Dasturlar | Open source programs | Introduce programs, with installation steps and a quiz |
| Loyihalar | Projects | Add projects and choose which ones show |
| Yo'nalishlar | Topics | The filter buttons |
| Rasmlar | Pictures | Upload pictures used inside articles |
| Havolalar | Links | Social and contact links |
| Xabarlar | Messages | What came through the contact form |
| Izohlar | Comments | Review, hide and delete |
| Foydalanuvchilar | Users | Members and admins |

A change shows on the site within a minute.

## Publishing an article

1. Open **Maqola va yangiliklar** and add a new entry.
2. Pick the kind: **Maqola** (article) or **Yangilik** (news).
3. Write the title, a short summary and the text in Markdown.
4. Save. The entry is a draft until **Saytda ko'rinsin** (show on the site) is ticked.
5. Open the entry again and use the **Ko'rib chiqish** (preview) link to see it as visitors will. The link works for 7 days for anyone who has it.
6. Tick **Saytda ko'rinsin** and save.

- **English version:** fill in the **Inglizcha** (English) section. Without it, the English side shows the Uzbek text.
- **Later publishing:** set a future time in **Chiqish vaqti** (publishing time).
- **Address:** addresses are in English and name the subject, such as `first-docker-container`, not the lesson number. Left empty, it's made from the English title, or from the Uzbek one when there is no English title. Don't change it after publishing, because old links would break.

### Pictures inside an article

1. Upload the picture under **Rasmlar** and describe what it shows.
2. Save, then copy the Markdown line the panel gives you.
3. Paste it into the article where the picture belongs.

Pictures can be up to 10 MB. They are scaled down to 1600 pixels and their location data is removed. Animated pictures are kept as they are.

## Making a quiz

1. Open **Testlar** and add a new entry. Write the title and a short summary.
2. Under **Savollar** (questions), write the question. Markdown and code blocks work here.
3. In **Javoblar** (answers), write one answer per line, 2 to 8 of them, and put `*` in front of the right one:

   ```
   A new image
   *A volume
   Another port
   ```

   The answers are plain text: Markdown marks such as `` ` `` show as they are.

4. **Tushuntirish** (explanation) is optional. It shows under the question after the visitor hands in the quiz.
5. For another question, press **Yana qo'shish: Savol**. Questions follow the **Tartib** (order) number.
6. Save, try the quiz with the **Ko'rib chiqish** (preview) link, then tick **Saytda ko'rinsin** and save.

- **English version:** translate the title and every question. The answers go in the same order, without `*`. Until everything is translated, the English side says the quiz is in Uzbek.
- **A quiz without questions** doesn't show on the site, even when it's ticked.

## Making a course

A lesson is an ordinary article, with its own address and comments. A course only puts articles in order.

1. Write the lessons as articles, and their quizzes under **Testlar**.
2. Open **Kurslar** and add a new entry. Write the title and a short summary.
3. Under **Darslar** (lessons), pick an article on each line, and its quiz if it has one. Lessons follow the **Tartib** (order) number.
4. Save, look at the course with the **Ko'rib chiqish** (preview) link, then tick **Saytda ko'rinsin** and save.

- **Lessons that aren't out yet** can already be in the course. Visitors see each one when its article is published.
- **Yakuniy test** (final quiz) is offered after the last lesson that is out, so fill it in when all lessons are published.
- **One article or quiz** belongs to one lesson only.
- **Deleting a course** keeps its articles and quizzes.

### Adding a Rust exercise

An exercise belongs to an article and shows under its text. The visitor writes Rust in the page, runs it and has it checked.

1. Open **Mashqlar** and add a new entry. Pick the article, and write the title and the task.
2. **Boshlang'ich kod** (starting code) is what the visitor begins with. **Yechim** (solution) opens when they ask for it.
3. Fill in one of these two:
   - **Tekshiruvlar** (checks), one per line: an expression, `=>` and the right answer, such as `double(4) => 8` or `greet("Ali") => "Salom, Ali!"`. Both sides are compared the way `{:?}` prints them, so a type in the answer has to derive `Debug`. An empty answer needs its type: `None::<i32>`.
   - **Kutilgan natija** (expected output): exactly what the program has to print.
4. Try the exercise on the site yourself, first with the starting code and then with the solution.

The code runs on the [Rust Playground](https://play.rust-lang.org), a public service of the Rust project, never on the site's own server. If the Playground is down, exercises can't be checked, and the page says so.

### Adding a lesson from the repository

A lesson can also be written as files. Each folder in `content/lessons` is one lesson, and the folder's name becomes its address:

| File | What it holds |
| --- | --- |
| `uz.md`, `en.md` | The text in Uzbek and English |
| `lesson.json` | The course, the place in it, topics, titles, summaries and the quiz. `*` marks the right answer in `options_uz`. The last lesson can name the course's final quiz in `final_quiz`, or hold the whole quiz there. The first lesson of a new course describes the course in `new_course` |
| `<name>.rs`, `<name>.solution.rs` | The starting code and the solution of an exercise listed under `labs` in `lesson.json` |

On the server, in the folder with the code, this publishes the lesson, its exercises and its quiz:

```bash
bash ops/add-lesson.sh build-your-own-docker-image
```

Before that, on a computer with Rust and Node.js, this checks that every solution passes, that no exercise is solved from the start, and that the code in the text compiles:

```bash
node --experimental-strip-types ops/check-lessons.mts
```

The publishing script adds everything or nothing, and it stops if the course already has a lesson in that place. After that the lesson is edited in the admin panel. A later change to the files doesn't reach the site.

## Adding an open source program

1. If the program gets a quiz, write it under **Testlar** first.
2. Open **Dasturlar** and add a new entry. The title is the program's name.
3. **Nimaning o'rniga** (instead of what) names the paid or closed programs it can take the place of.
4. **Tanishuv** (introduction) says what it is and who needs it. **O'rnatish** (installation) holds the steps. Both are Markdown.
5. Fill in **Sinalgan versiya** and **Sinalgan kun** (tested version and day) together, after trying the steps yourself.
6. Save, look at the page with the **Ko'rib chiqish** (preview) link, then tick **Saytda ko'rinsin** and save.

The video link can be added later. An English introduction needs English steps too.

### Adding a program from the repository

Each folder in `content/open-source` is one program, and the folder's name becomes its address:

| File | What it holds |
| --- | --- |
| `uz.md`, `en.md` | The introduction in Uzbek and English |
| `uz-install.md`, `en-install.md` | The installation steps |
| `program.json` | Title, summary, links, license, tested version, topics and the quiz. `*` marks the right answer in `options_uz` |
| `cover.png` or `cover.jpg` | Optional picture |

On the server, in the folder with the code, this publishes the program and its quiz:

```bash
bash ops/add-program.sh nextcloud
```

It adds everything or nothing. After that the program is edited in the admin panel. A later change to the files doesn't reach the site.

### Publishing a page a reader sent

Readers send pages as pull requests, see [Contributing](../CONTRIBUTING.md). GitHub's check loads every folder in `content/open-source` into an empty database, so a mistake in the files shows there.

1. Read the text and try the steps, or make sure the page says what wasn't tried. Look at the picture and the links.
2. Merge the pull request.
3. On the server, run `git pull --ff-only`, then `bash ops/add-program.sh <folder>`.

Their name and GitHub username come from `author` in `program.json`, and are under **Muallif** (author) in the panel. A fix to a page that is already out has to be carried over in the panel by hand.

## Open tasks

**Topshiriqlar** holds tasks from other people's projects. The filter **Holati** (state) has three values:

| State | Meaning |
| --- | --- |
| Topildi, ko'rib chiqing | Found on GitHub by itself. Not on the site |
| Saytda | On the site, as long as the task is open |
| Kerak emas | Not wanted. It isn't offered again |

1. Open a found task and follow **Manzil** (address) to read it on GitHub.
2. To show it, write **Nima qilish kerak** (what to do) and a short note in your own words, both languages, and set the state to **Saytda**.
3. To drop it, set **Kerak emas**. Several at once: tick them and use the action **Kerak emas deb belgilash**. Don't delete it, or it is found again.

You can add tasks from other places too, such as Weblate. Only GitHub ones are checked by themselves, the rest stay until you take them off.

`content/tasks/tasks.json` holds the first list. `bash ops/add-tasks.sh` on the server publishes it, and skips tasks that are already there.

## Adding an article from the repository

A folder in `content/articles` holds `uz.md`, `en.md` and `article.json` with the titles, summaries, topics and an optional quiz. On the server:

```bash
bash ops/add-article.sh first-open-source-contribution
```

It adds everything or nothing. After that the article is edited in the admin panel.

## Opening a community topic

1. Open **Hamjamiyat** and add a new entry, or press **Yangi mavzu ochish** (open a new topic) on the community page of the site.
2. Write the question or thought as the title, and the details in the text.
3. Tick the **Yo'nalishlar** (topics) it belongs to, so people can filter by them.
4. Tick **Saytda ko'rinsin** and save.

Members write under it at once, and their words are moderated like any other comment. To end a discussion, untick **Izoh yozish ochiq**: everything written stays, nothing new is accepted.

## Comments

- New comments are marked as not reviewed. Reviewing is a note for you only and changes nothing on the site.
- **Hide** a comment with the tick in the list, with the action menu, or from the site with the **Yashirish** (hide) button under it. A hidden comment can be shown again.
- **Delete** removes the text for good.
- To stop new comments on one article or topic, untick **Izoh yozish ochiq** (comments open) on it.
- The panel never lets you edit someone else's words.

## Members

Open **Foydalanuvchilar** and click a username. One page holds the account, the profile, the linked sign-in methods and the signed-in devices.

The action menu above the list works on everyone ticked:

| Action | Result |
| --- | --- |
| Bloklash va saytdan chiqarish | Blocks the account and signs it out. Its profile and comments disappear until it's unblocked. Staff accounts are skipped |
| Blokdan chiqarish | Unblocks |
| Profilini yashirish / ko'rsatish | Hides or shows the public profile |
| Rasmini olib tashlash | Removes the photo |
| Hamma qurilmadan chiqarish | Signs the member out everywhere |

- **Reset a password:** use the password link on the member's page. All their devices are signed out.
- **Change a username:** edit **Login** on the member's page and save.
- **Your own account** can't be deleted from the panel, so the site is never left without an admin.

## Reserved usernames

Names that could be used to pose as the owner or as support, such as `admin`, `support` and `shakhzodtojiev`, look taken to everyone. Only a superuser can take one, in the site settings or in the panel. The list is `RESERVED` in `backend/accounts/names.py`.
