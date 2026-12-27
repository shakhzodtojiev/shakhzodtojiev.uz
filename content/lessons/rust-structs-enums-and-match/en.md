So far you used ready-made types: numbers, text, `bool`. Real programs have things like a book, an order or a payment status. In this lesson you make types of your own for them.

## struct: several values together

```rust
struct Book {
    title: String,
    pages: u32,
    read: bool,
}

fn main() {
    let mut book = Book {
        title: String::from("Bygone Days"),
        pages: 400,
        read: false,
    };
    book.read = true;
    println!("{}, {} pages, read: {}", book.title, book.pages, book.read);
}
```

A `struct` says which fields there are, and then you make as many values of it as you like. You reach a field with a dot.

## impl: a type’s own functions

```rust
struct Book {
    title: String,
    pages: u32,
}

impl Book {
    fn new(title: &str, pages: u32) -> Book {
        Book { title: title.to_string(), pages }
    }

    fn is_long(&self) -> bool {
        self.pages > 300
    }

    fn add_pages(&mut self, more: u32) {
        self.pages += more;
    }
}

fn main() {
    let mut book = Book::new("My Rust notebook", 290);
    println!("{}", book.is_long());
    book.add_pages(50);
    println!("{}: {}", book.title, book.is_long());
}
```

- `&self` only reads the value, `&mut self` changes it. These are the references from the last lesson.
- `new` has no `self`, so you call it as `Book::new(...)`. It isn’t a special word, just a habit.
- The field and the variable are both called `pages`, so `pages` is enough instead of `pages: pages`.

## enum: one of several variants

An order is new, on the way or delivered, and never two of these at once. That’s what an `enum` is for:

```rust
enum Order {
    New,
    OnTheWay { days: u32 },
    Delivered,
}

fn describe(order: &Order) -> String {
    match order {
        Order::New => String::from("Received"),
        Order::OnTheWay { days } => format!("Arrives in {days} days"),
        Order::Delivered => String::from("Delivered"),
    }
}

fn main() {
    println!("{}", describe(&Order::New));
    println!("{}", describe(&Order::OnTheWay { days: 2 }));
    println!("{}", describe(&Order::Delivered));
}
```

A variant can carry data of its own: an order on the way knows how many days are left, which would make no sense for the others.

## match: looking at every case

`match` compares a value with the variants and runs the one that fits. The best part: if you forget a variant, the program won’t build.

```rust error
enum Light {
    Red,
    Yellow,
    Green,
}

fn can_go(light: Light) -> bool {
    match light {
        Light::Red => false,
        Light::Green => true,
    }
}

fn main() {
    println!("{}", can_go(Light::Yellow));
}
```

The error is precise: `non-exhaustive patterns: Light::Yellow not covered`. If you add a variant tomorrow, the compiler shows you every place that has to deal with it.

`match` works with numbers too. `_` means “everything else”:

```rust
fn day_kind(day: u32) -> &'static str {
    match day {
        1..=5 => "a working day",
        6 | 7 => "a day off",
        _ => "no such day",
    }
}

fn main() {
    println!("{}", day_kind(3));
    println!("{}", day_kind(7));
    println!("{}", day_kind(9));
}
```

`&'static str` is ready text that is always there inside the program.

## derive: ready-made abilities

To print or compare your own type, add one line above the `struct` or `enum`:

```rust
#[derive(Debug, Clone, PartialEq)]
struct Point {
    x: i32,
    y: i32,
}

fn main() {
    let a = Point { x: 1, y: 2 };
    let b = a.clone();
    println!("{a:?}");
    println!("{}", a == b);
}
```

`Debug` prints the value with `{:?}`, `Clone` lets you copy it, and `PartialEq` lets you compare with `==`.

## Remember

- A `struct` keeps values together, an `enum` picks one of several variants.
- A type’s own functions go inside `impl`.
- `match` makes you look at every variant.
- Get used to adding `#[derive(Debug)]` to your types, it helps when you look for a mistake.

The next lesson introduces two ready-made enums, `Option` and `Result`. They are how Rust deals with errors.
