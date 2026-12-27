Ownership is the most important idea in Rust. Thanks to it, Rust frees memory by itself, without a garbage collector as in Python or Java, and without freeing it by hand as in C. It feels strange at first, but there are only three rules:

1. Every value has an owner.
2. There is only one owner at a time.
3. When the owner leaves its block, `{ }`, the value is removed from memory.

## A value changes its owner

A `String` is text that can grow, and it lives in a separate place in memory. Give it to another name, and the owner changes:

```rust error
fn main() {
    let first = String::from("Navoi");
    let second = first;
    println!("{first} {second}");
}
```

The error is `borrow of moved value: first`. The value **moved** to `second`, and `first` is an empty name now. If both stayed owners, Rust would free the same memory twice.

Small values such as numbers, `bool` and `char` don’t move, they are copied. After `let b = a;` both numbers keep working.

Passing a value to a function moves it too:

```rust error
fn show(text: String) {
    println!("{text}");
}

fn main() {
    let city = String::from("Bukhara");
    show(city);
    println!("{city}");
}
```

## Borrowing

Most functions only need to look at a value, not to own it. With `&` you lend the value: this is called a **reference**.

```rust
fn show(text: &str) {
    println!("{text}");
}

fn main() {
    let city = String::from("Bukhara");
    show(&city);
    show("Khiva");
    println!("{city} is still mine");
}
```

When a function only reads text, make its type `&str`. It accepts both a `&String` and ready text in quotes.

When you do need a real copy, there is `clone()`: `let second = first.clone();`. It makes new text in memory, so use it when you need a copy, not to make an error go away.

## Borrowing to change

You can’t change a value through a plain reference. For that you need `&mut`:

```rust
fn add_title(name: &mut String) {
    name.push_str(" aka");
}

fn raise(price: &mut u32) {
    *price += 500;
}

fn main() {
    let mut name = String::from("Sardor");
    add_title(&mut name);
    println!("{name}");

    let mut price = 3_000;
    raise(&mut price);
    println!("{price}");
}
```

`mut` appears in three places: on the variable, in the function’s type and in the call. `*price` means “the value this reference points at”. (*Aka*, older brother, is how you politely address a man in Uzbek.)

There is one strict rule here: at any moment you have either **any number of plain references** or **a single `&mut`**. Never both:

```rust error
fn main() {
    let mut name = String::from("Sardor");
    let look = &name;
    name.push_str(" aka");
    println!("{look}");
}
```

If the text changed while `look` was pointing at it, the reference could go stale. In other languages such a mistake shows up while the program runs. Rust catches it before the program starts.

## Which one do I write?

| What the function does | How to write it |
| --- | --- |
| only reads | `&str`, `&i32` |
| changes it | `&mut String` |
| takes it for itself | `String` |

When in doubt, start with the first.

## Remember

- A `String` moves when you give it to another name or a function. Numbers are copied.
- `&` lends a value: others can look, and the owner stays the same.
- `&mut` allows changes, and there is only one at a time.
- A function that reads text should take `&str`.

In the next lesson you make types of your own: `struct` and `enum`.
