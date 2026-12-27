The last lesson of the course. You put together what you’ve learned and write a useful terminal program: it opens a text file, counts the lines and words, and shows the three most common ones.

You need Rust on your computer for this lesson, and lesson 1 shows how to install it. If you haven’t yet, read the text and do the exercises below in the browser: the main pieces of the program are there.

## First, two new things

A **Vec** is a list of values of one type, and it can grow:

```rust
fn main() {
    let mut prices = vec![12, 7, 30];
    prices.push(5);
    println!("{} of them, the first is {}", prices.len(), prices[0]);

    let cheap: Vec<i32> = prices.iter().copied().filter(|price| *price < 15).collect();
    println!("{cheap:?}");

    let total: i32 = prices.iter().sum();
    println!("{total}");
}
```

`iter()` goes through the list one by one, `filter` keeps the ones that fit, and `collect` gathers the result into a new list. `copied()` gives the numbers themselves instead of references.

A **HashMap** keeps values by key, like a dictionary. Here the key is a word, and the value is how many times it appeared:

```rust
use std::collections::HashMap;

fn main() {
    let mut counts = HashMap::new();
    for word in ["bread", "tea", "bread"] {
        *counts.entry(word).or_insert(0) += 1;
    }
    println!("{}", counts["bread"]);
    println!("{:?}", counts.get("milk"));
}
```

`entry(word).or_insert(0)` adds the word with a zero if it isn’t there yet, and gives a `&mut` reference to its value. `get` returns an `Option`, because the word may not be found.

## Create the project

```bash
cargo new wordcount
cd wordcount
```

Replace everything in `src/main.rs` with this code:

```rust
use std::collections::HashMap;
use std::process::ExitCode;
use std::{env, fs};

fn count_words(text: &str) -> HashMap<String, usize> {
    let mut counts = HashMap::new();
    for word in text.split_whitespace() {
        let word = word.trim_matches(|c: char| !c.is_alphanumeric()).to_lowercase();
        if !word.is_empty() {
            *counts.entry(word).or_insert(0) += 1;
        }
    }
    counts
}

fn main() -> ExitCode {
    let Some(path) = env::args().nth(1) else {
        eprintln!("Give me a file: wordcount text.txt");
        return ExitCode::FAILURE;
    };
    let text = match fs::read_to_string(&path) {
        Ok(text) => text,
        Err(error) => {
            eprintln!("Couldn’t open {path}: {error}");
            return ExitCode::FAILURE;
        }
    };

    println!("Lines: {}", text.lines().count());
    println!("Words: {}", text.split_whitespace().count());

    let mut words: Vec<(String, usize)> = count_words(&text).into_iter().collect();
    words.sort_by(|a, b| b.1.cmp(&a.1).then(a.0.cmp(&b.0)));
    println!("Most common words:");
    for (word, count) in words.iter().take(3) {
        println!("{count:>4}  {word}");
    }
    ExitCode::SUCCESS
}
```

What is new here:

- `env::args()` gives the words written after the command. The one at zero is the program’s own name, so you take `nth(1)`.
- `let Some(path) = ... else { ... }` means “take the value if there is one, otherwise leave right here”.
- `eprintln!` writes to a separate channel for errors. If you send the program’s output to a file, error messages don’t get mixed into it.
- `ExitCode` tells other programs whether the work was done.
- `trim_matches` removes full stops and commas around a word, and `to_lowercase` makes “Book” and “book” one word.
- `sort_by` sorts by the count first, then by the alphabet. A HashMap has no order of its own.

## Run it

Create a file called `text.txt` in the project folder:

```text
The weather is good today.
Today I read a book, tomorrow I read a book too.
A book is a good friend.
```

The words for your program go after `--`:

```bash
cargo run -- text.txt
```

```text
Lines: 3
Words: 22
Most common words:
   4  a
   3  book
   2  good
```

Now give it a file that isn’t there: `cargo run -- missing.txt`. The program doesn’t crash, it tells you the reason.

## Write tests

Tests show that old things still work after you change the code. Add this to the end of `src/main.rs`:

```rust
#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn counts_the_same_word_once() {
        let counts = count_words("Apple, pear and apple.");
        assert_eq!(counts["apple"], 2);
        assert_eq!(counts["pear"], 1);
        assert_eq!(counts.len(), 3);
    }

    #[test]
    fn empty_text_has_no_words() {
        assert!(count_words(" ... ").is_empty());
    }
}
```

```bash
cargo test
```

You will see `2 passed`. `#[cfg(test)]` keeps this part out of the normal program. `assert_eq!` fails the test when two values differ, and shows both.

## Make the finished program

```bash
cargo build --release
```

The finished file is `target/release/wordcount`, or `wordcount.exe` on Windows. Copy it to another computer with the same system and it works there even without Rust. To call it from any folder on yours:

```bash
cargo install --path .
wordcount text.txt
```

## What next?

- Add something of your own: choose how many words to show, or skip the short ones.
- Read [the Rust book](https://doc.rust-lang.org/book/). It is free and goes deeper into everything here.
- Pick your first open source task in the [Contribute](/en/contribute) section.

## Remember

- A `Vec` is a list, and a `HashMap` holds pairs of keys and values.
- Everything from outside, both the file’s name and the file itself, may be missing. The types remind you of that.
- When the counting is in its own function, it is easy to test.
- `cargo build --release` gives you one finished file.

That’s the end of the course! After the exercises take the lesson quiz, and then the final quiz on the whole course.
