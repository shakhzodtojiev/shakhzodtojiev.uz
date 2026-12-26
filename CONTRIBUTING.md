# Contributing

Thank you for wanting to help. Questions, issues and pull requests are welcome in Uzbek or English. If this is your first contribution anywhere, start with [the guide](https://shakhzodtojiev.uz/articles/first-open-source-contribution) ([in English](https://shakhzodtojiev.uz/en/articles/first-open-source-contribution)).

*O‘zbekcha: savol va o‘zgarishlaringizni o‘zbekcha yozavering. Sahifa namunasi `content/open-source/_template` papkasida, u o‘zbekcha.*

## Write a page about a program

The most useful thing you can send is a page about an open source program that you use yourself. It appears in the [Open source](https://shakhzodtojiev.uz/open-source) section with your name on it.

1. Copy `content/open-source/_template` to a new folder named after the program, in lowercase letters and hyphens: `content/open-source/jellyfin`. That name becomes the address of the page.
2. Fill in the files:

   | File | What | Required |
   | --- | --- | --- |
   | `program.json` | Name, links, license, your name and the quiz | Yes |
   | `uz.md` | What the program is and who needs it | Yes |
   | `uz-install.md` | How to install, update and remove it | No |
   | `en.md`, `en-install.md` | The same in English | No |
   | `cover.png` or `cover.jpg` | A picture of the program, 10 MB at most | No |

3. Open a pull request. A check runs by itself and says what is wrong, if anything is.

In the browser: open the [`content/open-source`](content/open-source) folder on GitHub, press **Add file**, then **Create new file**, and type `your-program/uz.md` as the name. GitHub makes a copy of the repository for you.

**What makes a good page**

- You ran every step yourself. `tested_version` and `tested_at` say on which version and when. If you couldn't try something, the text says so.
- It is honest: what the program can't do is there too.
- Short sentences and plain words. Explain a technical word the first time you use it.
- Uzbek in the Latin alphabet, with `‘` in o‘ and g‘ and `’` elsewhere.
- No real passwords, keys, addresses or personal data in the text and pictures. Use `example.com`.
- No advertising and no referral links.

**The quiz** has 2 to 10 questions about what is on the page. The right answer starts with `*`. Answers are plain text, without Markdown. Leave the whole `quiz` part out if you don't want one.

**Topics** are `backend`, `frontend`, `ai`, `cloud` and `monitoring`. An empty list is fine.

**English is optional.** Without it the English side shows your page in Uzbek with a note. If you add English, add it everywhere: `title_en`, `summary_en`, and `text_en`, `options_en` and `explanation_en` in every question. The two existing pages are full examples.

**Your text stays yours.** The code of this repository is under the MIT License, the texts in `content/` are not. By sending a page you confirm that you wrote it, and you agree that it is published on shakhzodtojiev.uz under your name and edited or translated when needed.

I read every page before it goes out, and may ask questions first.

## Suggest a program or report a mistake

[Open an issue](https://github.com/shakhzodtojiev/shakhzodtojiev.uz/issues/new/choose). For a mistake, say which page it is on and what you expected.

A fix to an existing page can also come as a pull request that changes its files in `content/`. The live text is in the site's database, so I carry the fix over by hand after merging.

## Change the code

[Development](docs/development.md) explains how to run the site and its tests. For anything bigger than a small fix, open an issue first, so we agree on the idea before you spend time on it.

- One pull request, one change.
- Run the checks listed there. GitHub runs them again on your pull request.
- A change in how the site works updates its tests and its docs too.

## Security

Don't open an issue for a security problem. Write through the [contact form](https://shakhzodtojiev.uz/en#write).
