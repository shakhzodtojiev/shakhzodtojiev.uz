An open source program is built together: someone writes code, someone translates, someone finds a mistake and reports it. You don't have to be a great programmer to make your first contribution. Fixing a single word is a real one.

This guide walks the whole way with you, from picking a task to having your change accepted. A browser and a free GitHub account are enough. You open the account at [github.com](https://github.com/signup).

## Five words

These come up all the time on GitHub. Once you know them, the rest is easy:

- **Repository** (repo for short): the place that holds all the files of a project and their history.
- **Issue:** a page with a task, a bug or a question.
- **Fork:** a copy of someone else's repo in your own account. You can change anything there, and nothing happens to the original.
- **Commit:** one saved change with a short note.
- **Pull request** (PR for short): a request that says “here is my change, please add it to the project”.

## 1. Pick a task

The [Contribute](/en/contribute) page lists tasks that someone who knows Uzbek can do. For your first time, take one marked “All in the browser”.

You can also start with a program you use. Open **Issues** on its GitHub page and look for the label `good first issue`: that is how projects mark work that suits newcomers.

## 2. Read the rules

Many projects have a file called `CONTRIBUTING.md`. It says how to send a change. It takes five minutes, and it saves your work from being sent back.

If you translate, check one thing in particular: does the project accept AI translation? Many don't, because they need a person who knows the language.

## 3. Say that you've taken it

Leave a short comment on the task, so that nobody else starts the same work. Most projects write in English:

```
Hi! I'd like to work on this.
```

In a project run by Uzbeks you can write in Uzbek. Unless the rules say otherwise, you don't have to wait for permission. Just start.

## 4. Change the file

For a small change you install nothing on your computer:

1. Sign in to GitHub, open the file and press the pencil icon.
2. GitHub says you need a copy to make changes. Press **Fork this repository**.
3. Change the text. Touch only what the task is about, and don't “fix” other things along the way.
4. Press **Commit changes...** and write what you did in one line, for example: `Fix a typo in the Uzbek translation`.
5. Press **Propose changes**.

## 5. Open a pull request

GitHub now shows your change: red is the old line, green is the new one. If everything is right, write a title and a description.

The description needs two things: what you changed and how you checked it. Add the number of the task too:

```
Adds three brand names that must stay as they are.
Checked on the converter page.

Closes #103
```

The line `Closes #103` is useful: when the change is accepted, task 103 closes by itself. At the end press **Create pull request**.

## 6. Wait for the answer

Projects are often run by volunteers too, so an answer may take a few days. It is usually one of three:

- **Accepted** (merged). Congratulations, your work is now part of the project.
- **Changes requested.** This is a good sign: someone has read your work. You change the same file again in your own copy, on the same branch, and the PR updates by itself. Don't open a new one.
- **Declined.** Read why and don't take it to heart. It happens to everyone.

If it stays quiet for about two weeks, one polite reminder is fine.

## For bigger work: on your computer

When several files change, or you have to run the program to check it, you use Git. First press **Fork** on the project's page, then download your copy. Put your own names in place of `YOUR-NAME` and `PROJECT`:

```sh
git clone https://github.com/YOUR-NAME/PROJECT.git
cd PROJECT
git switch -c my-change
```

The last command opens a separate branch, so your change stays apart from the main one. After you've changed the files:

```sh
git diff
git add .
git commit -m "Fix a typo in the Uzbek translation"
git push -u origin my-change
```

`git diff` shows what you changed, so read it every time. After `git push`, a **Compare & pull request** button appears in your copy on GitHub, and the rest is the same as in step 5.

Some projects ask for a signature on the commit (`Signed-off-by`). Then you add `-s` to `git commit`: `git commit -s -m "..."`.

## Practice on this site

The code of this site is open too. If you write a page about a program you use, it appears here with your name on it, and it is your first pull request as well. How to write one is [here](/en/contribute#write-page).

Now test yourself: [a quiz with 5 questions](/en/quizzes/first-open-source-contribution).
