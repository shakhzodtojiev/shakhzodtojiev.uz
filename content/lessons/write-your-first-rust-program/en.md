Rust is a fast programming language that catches memory mistakes before a program runs. People write parts of browsers, servers, terminal programs and operating systems in it. This course starts from the very beginning.

You don’t have to install anything to begin: in the lab at the end of the lesson, you run code right on this page.

## Your first program

```rust
fn main() {
    println!("Salom, Rust!");
}
```

- `fn main()` is where the program begins. Rust always starts a program from this function.
- `println!` prints text on the screen. The `!` means it’s a macro: for now, use it like a function.
- Every statement ends with a semicolon `;`.

*Salom* is Uzbek for hello. The exercises use it too, because the same code serves both languages of this site.

## Variables

`let` gives a value a name. Values take the place of `{}` in the text, and you can also write the name inside the braces:

```rust
fn main() {
    let city = "Tashkent";
    let temperature = 34;
    println!("{city}: {temperature} degrees");
    println!("Tomorrow {} degrees", temperature + 2);
}
```

In Rust a variable normally **doesn’t change**. This code won’t run:

```rust error
fn main() {
    let score = 10;
    score = 15;
    println!("{score}");
}
```

The compiler, the tool that turns code into a program, shows the mistake before anything runs: `cannot assign twice to immutable variable`. It adds advice too: `consider making this binding mutable`. When a value has to change, you write `mut`:

```rust
fn main() {
    let mut score = 10;
    println!("Before: {score}");
    score = 15;
    println!("After: {score}");
}
```

Why? In a big program you see at a glance which values can change, and the others never change by surprise.

## Types

Every value has a type. Rust usually works it out by itself, and you can write it when you want to:

| Type | What | Example |
| --- | --- | --- |
| `i32` | whole number | `let age: i32 = 20;` |
| `u32` | whole number, never negative | `let count: u32 = 3;` |
| `f64` | number with a fraction | `let price: f64 = 12.5;` |
| `bool` | true or false | `let open = true;` |
| `&str` | text | `let name = "Ali";` |

Rust doesn’t mix types for you. To multiply a whole number by a fraction, convert it first with `as`:

```rust
fn main() {
    let count = 3;
    let price = 12.5;
    let total = count as f64 * price;
    println!("Total: {total}");
    println!("7 / 2 = {}", 7 / 2);
    println!("7.0 / 2.0 = {}", 7.0 / 2.0);
}
```

`7 / 2` gives 3: dividing whole numbers drops the fraction.

## Installing it on your computer

To write your own programs, install Rust. The [official page](https://www.rust-lang.org/tools/install) shows the way for your system. On macOS and Linux one command is enough:

```bash
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
```

Open the terminal again and create a project:

```bash
cargo new salom
cd salom
cargo run
```

`cargo` is Rust’s main helper: it creates projects, builds the code, runs it and downloads libraries. The code is in `src/main.rs`, and `cargo run` builds it and runs it at once.

## Don’t be afraid of errors

While you learn Rust, you will argue with the compiler a lot. Read its message from the top: the first line says what is wrong, `-->` says on which line, and `help:` says how to fix it.

## Remember

- A program starts at `fn main()`.
- `let` names a value, and `let mut` is for one that has to change.
- Types don’t mix by themselves, you convert them with `as`.
- `cargo run` builds a project and runs it.

Now do the exercises below. The next lesson is about functions, conditions and loops.
