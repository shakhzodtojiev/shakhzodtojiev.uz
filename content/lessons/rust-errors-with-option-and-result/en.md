A user types a letter instead of a number, a search finds nothing, a file won’t open. In many languages this stops the program by surprise. In Rust “there may be no answer” is written in the type itself, so you can’t forget it.

## Option: something or nothing

Rust has no `null`. In its place there is an ordinary enum, like the ones in the last lesson: `Some(value)` when there is a value, and `None` when there isn’t.

```rust
fn find_price(name: &str) -> Option<u32> {
    match name {
        "bread" => Some(4_000),
        "milk" => Some(14_000),
        _ => None,
    }
}

fn main() {
    match find_price("bread") {
        Some(price) => println!("{price} soums"),
        None => println!("No such product"),
    }
}
```

You can’t write `find_price("bread") + 100`: an `Option<u32>` isn’t a number. First you check that there is a value inside.

There are shorter ways to check:

```rust
fn find_price(name: &str) -> Option<u32> {
    if name == "bread" { Some(4_000) } else { None }
}

fn main() {
    // When only one case matters
    if let Some(price) = find_price("bread") {
        println!("Found: {price}");
    }

    // Another value in place of nothing
    let price = find_price("tea").unwrap_or(0);
    println!("{price}");
}
```

## Result: an answer or an error

When the reason matters too, there is `Result`: `Ok(answer)` or `Err(error)`. `parse`, which turns text into a number, returns exactly that:

```rust
fn main() {
    let answers = ["42", "five", "-7"];
    for text in answers {
        match text.parse::<u32>() {
            Ok(number) => println!("{text}: a number, twice that is {}", number * 2),
            Err(error) => println!("{text}: an error, {error}"),
        }
    }
}
```

`parse::<u32>()` says which type to turn it into. `-7` failed as well, because a `u32` is never negative.

You can return errors of your own:

```rust
fn split_bill(total: u32, people: u32) -> Result<u32, String> {
    if people == 0 {
        return Err(String::from("there has to be someone to pay"));
    }
    Ok(total / people)
}

fn main() {
    println!("{:?}", split_bill(90_000, 3));
    println!("{:?}", split_bill(90_000, 0));
}
```

## The ? sign: passing an error up

When each of several steps can fail, writing `match` every time gets long. `?` shortens it: with `Ok` it takes the value out, and with `Err` it leaves the function at once with that error.

```rust
use std::num::ParseIntError;

fn area(width: &str, height: &str) -> Result<u32, ParseIntError> {
    let width: u32 = width.trim().parse()?;
    let height: u32 = height.trim().parse()?;
    Ok(width * height)
}

fn main() {
    println!("{:?}", area("3", " 4 "));
    println!("{:?}", area("3", "four"));
}
```

`?` works only in a function that returns a `Result` (or an `Option`) itself. `trim()` removes the spaces around the text.

To change the type of an error, there is `map_err`:

```rust
fn read_age(text: &str) -> Result<u32, String> {
    let age: u32 = text.trim().parse().map_err(|_| format!("{text} is not a number"))?;
    Ok(age)
}

fn main() {
    println!("{:?}", read_age("20"));
    println!("{:?}", read_age("twenty"));
}
```

`|_| ...` is a small function without a name. The `_` means “I don’t need the error that came in”.

## About unwrap

`unwrap()` takes the value out, and stops the program when there isn’t one:

```rust
fn main() {
    let number: u32 = "42".parse().unwrap();
    println!("{number}");
}
```

It’s handy while you experiment. In a program that people use, don’t put `unwrap()` on anything that comes from a user or a file: a single wrong letter would bring the program down.

## Which one to choose

| Situation | Type |
| --- | --- |
| no answer is normal, as in a search | `Option` |
| the reason matters too | `Result` |
| a bug in the program, no way to go on | `panic!` |

## Remember

- `Option` says whether there is a value, `Result` holds an answer or an error.
- The compiler makes you look at both cases.
- `?` passes an error to the function that called yours.
- `unwrap()` is for experiments, not for data from outside.

In the last lesson you put it all together and write a real terminal program that counts the words in a text.
