# Features

## Pages

| Page | Uzbek | English |
| --- | --- | --- |
| Home | `/` | `/en` |
| Articles | `/articles`, `/articles/<slug>` | `/en/articles`, `/en/articles/<slug>` |
| News | `/news`, `/news/<slug>` | `/en/news`, `/en/news/<slug>` |
| Community | `/community`, `/community/<slug>` | `/en/community`, `/en/community/<slug>` |
| Lessons | `/lessons`, `/lessons/<slug>` | `/en/lessons`, `/en/lessons/<slug>` |
| Quizzes | `/quizzes`, `/quizzes/<slug>` | `/en/quizzes`, `/en/quizzes/<slug>` |
| Open source programs | `/open-source`, `/open-source/<slug>` | `/en/open-source`, `/en/open-source/<slug>` |
| Contribute | `/contribute` | `/en/contribute` |
| Ranking | `/ranking` | `/en/ranking` |
| Projects | `/projects` | `/en/projects` |
| Sign in | `/login` | `/en/login` |
| Sign up | `/signup` | `/en/signup` |
| Password reset | `/password`, `/password/<uid>/<token>` | `/en/password`, `/en/password/<uid>/<token>` |
| Settings | `/settings` | `/en/settings` |
| Member profile | `/members/<username>` | `/en/members/<username>` |
| Privacy | `/privacy` | `/en/privacy` |

The words are the same in both languages, and the English side adds `/en`. Every page links to itself in the other language.

Until 25 December 2026 the Uzbek side used Uzbek words, such as `/maqolalar`. Those addresses still work: `next.config.ts` redirects them for good, along with the five pages whose own names were in Uzbek until 27 December 2026.

## Home

A headline, a short introduction and a photo, then the latest articles, news, courses, open source programs, open tasks, community topics, quizzes and projects, an about section and the contact form. Topic buttons filter the page. A topic becomes a button only when something is published under it, and the community and projects sections disappear while they are empty.

## Articles and news

- Written in Markdown: headings, lists, tables, quotes, links, pictures and code with highlighting. HTML in the text is ignored.
- Drafts are invisible to visitors. The admin panel gives a private preview link that works for 7 days.
- A future date publishes the post by itself at that time.
- Each post shows its reading time, topics and up to three more posts.
- Lists show 12 posts a page and can be filtered by topic.
- A post without an English version still opens on the English side, in Uzbek, with a note and the right language mark for screen readers and search engines.

## Lessons

- A course is a list of articles in order. Each lesson keeps its article address, its comments and its place in the article list.
- A lesson says which course it belongs to and which lesson it is. Under the text there is its quiz, the previous lesson and the next one.
- The quiz of a lesson leads back to the lesson and on to the next one. After the last lesson the course can offer a final quiz.
- Lessons that aren't published are left out, and the numbers follow.
- The section and its menu link appear once a course has a published lesson.

## Rust exercises

- An article can end with exercises. Each has a task, a field with code to start from, a hint and a solution to open.
- **Tekshirish** (check) compares the answers of the visitor's code with the right ones and shows them side by side. **Ishga tushirish** (run) runs the program as it is. When the code doesn't compile, the compiler's own message shows, with the line numbers of the field.
- Tab and Enter indent the code. Esc and then Tab leaves the field, so the keyboard never gets stuck.
- What the visitor wrote and which exercises they solved stay in their browser. No account is needed.
- The code runs on the Rust Playground, a public service of the Rust project. Exercises need JavaScript, and the page says so without it.

## Quizzes

- Anyone can take a quiz, without an account. The result shows at once: the score, the right answers and the explanations.
- The right answers reach the browser only after every question is answered.
- Without an account nothing is stored. For a signed-in member the site keeps the first and the best result of each quiz, never the answers.
- Results show on the member's own profile. Others see them only after the member joins the ranking.
- Quizzes work without JavaScript.
- The section and its menu link appear once the first quiz is published.

## Ranking

- One point for each right answer. Only the first try at a quiz counts, because the right answers show after it. Equal points share a place.
- Nobody is in it without agreeing. Members join on the page itself and leave in settings, where they can also delete all their results.
- A member with a hidden profile takes part by name, without a link to the profile. Admin accounts don't take part.

## Open source programs

- Each program has its own page: what it does, which paid or closed programs it takes the place of, its license and official links.
- The installation steps say which version they were tried on, and when.
- A program can have a quiz and a link to a video lesson. The quiz leads back to the program.
- Drafts, preview links, scheduled publishing, topic filters and both languages work as they do for articles.
- The section and its menu link appear once the first program is published.

## Contributing

- `/contribute` lists open tasks in other people's open source projects that someone who knows Uzbek can do: translation, texts, code and trying things out. Each says what the project is, and whether the browser is enough.
- GitHub is asked four times a day whether the tasks are still open. A closed or taken one leaves the page, and comes back if it's reopened.
- New tasks are found on GitHub too, but wait for the owner in the admin panel. Nothing shows until the owner words it.
- The page links to a guide for the first contribution once that article is published.
- Readers can write a page about a program and send it through GitHub, see [Contributing](../CONTRIBUTING.md). Their name shows on the page.

## Community

A place to exchange views. The owner opens a topic, and any member can write under it.

- Only the owner opens topics, in the admin panel. The community page shows the owner a button for it.
- A topic is written like an article: Markdown, both languages, drafts, preview links, scheduled opening and topic filters.
- The list puts the most recently active topic first and shows how many comments each one has.
- The link in the menu appears once the first topic is out. The owner sees it earlier.

## Projects

Each project has a one-line summary, a description, its technologies, a status (running, open source, in progress) and links to the code and the live site. Every project is hidden until the owner publishes it.

## Comments

Comments belong to articles and community topics, not to news.

- Members write comments and reply one level deep, edit and delete their own.
- Visitors who aren't signed in get a link to sign in and come back to the same page.
- Text supports simple Markdown: code, lists, quotes and links. Tables, footnotes, headings and embedded pictures are left out on purpose.
- A comment shows at once, without approval. An admin can hide any comment from the site or the admin panel.
- Deleting a comment that has replies leaves an empty place, so the replies still make sense.
- Comments can be closed for a single article or topic.

## Accounts

Anyone can sign up. A member can sign in with a password, Google, Telegram, GitHub or an email code. Methods without keys stay hidden, see [Accounts and sign-in](accounts.md).

In settings a member can change:

- the profile: name, job, city, about, links and whether the profile is public
- the photo, which is cropped to a square
- the username and email
- the password
- the linked sign-in methods
- whether quiz results show to others, and the results themselves, which can be deleted
- the signed-in devices, one by one or all at once
- the account itself, which can be deleted for good

## Contact form

Takes a name, a way to reply and a message. Messages arrive in the admin panel. An invisible field catches simple spam bots, and one address can send 5 messages an hour.

## Design

- A graphite and yellow palette with a light and a dark look. The visitor picks light, dark or same as system, and the choice is kept in a cookie so the page never flashes the wrong colors.
- Works on phones and with a keyboard, with visible focus and labels for screen readers.
- Most pages, including sign-in and settings, work without JavaScript.

## Search engines and feeds

- Titles, descriptions, Open Graph pictures and links between the two languages on every public page.
- Structured data for the person, articles and news.
- `/sitemap.xml` lists only sections, posts, community topics, courses and quizzes that have content, `/robots.txt` points to it, and `/feed.xml` is an RSS feed of articles and news in Uzbek.
- Account pages and member profiles are kept out of search results.
