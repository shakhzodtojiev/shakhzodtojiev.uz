In the first lesson all the code was inside `main`. In this one you split it into functions, choose a path with conditions, and repeat work with loops.

## Functions

A function is a named piece of code: it takes values, does its work and returns an answer.

```rust
fn double(n: i32) -> i32 {
    n * 2
}

fn main() {
    println!("{}", double(4));
    println!("{}", double(21));
}
```

- `n: i32` is the value the function takes. In a function you always write the types.
- `-> i32` says what type of answer comes back. When nothing comes back, leave this part out.
- The last line, `n * 2`, has no semicolon. That’s why it is the function’s answer.

Adding a semicolon there is the most common mistake:

```rust error
fn double(n: i32) -> i32 {
    n * 2;
}

fn main() {
    println!("{}", double(4));
}
```

The compiler says `expected i32, found ()` and points at the exact place with `remove this semicolon to return this value`. `()` means “nothing”: the semicolon threw the answer away.

To leave a function early, there is `return`: `return 0;`.

## Conditions

```rust
fn ticket(age: u32) -> u32 {
    if age < 7 {
        0
    } else if age < 18 {
        15_000
    } else {
        30_000
    }
}

fn main() {
    println!("Child: {} soums", ticket(5));
    println!("Student: {} soums", ticket(14));
    println!("Adult: {} soums", ticket(30));
}
```

`if` gives a value too, so its result became the function’s answer directly. The `_` in numbers only makes them easier to read.

A condition is always a `bool`: you can’t write `if age {`. You compare with `==`, `!=`, `<`, `<=`, `>`, `>=`, and join conditions with `&&` (and), `||` (or) and `!` (not).

## Loops

When you know how many times to repeat, use `for`:

```rust
fn main() {
    for n in 1..=5 {
        println!("{n} x 7 = {}", n * 7);
    }
}
```

`1..=5` goes from one to five, with 5 included. `1..5` leaves 5 out.

To repeat while a condition holds, use `while`:

```rust
fn main() {
    let mut money = 100;
    let mut years = 0;
    while money < 200 {
        money += money / 10;
        years += 1;
    }
    println!("{money} after {years} years");
}
```

`money += 10` is short for `money = money + 10`. `loop` never stops by itself, you leave it with `break`.

## All together

Adding up several numbers. `total` is outside the loop, otherwise it would start from zero every time round:

```rust
fn sum_of_squares(n: u32) -> u32 {
    let mut total = 0;
    for i in 1..=n {
        total += i * i;
    }
    total
}

fn main() {
    println!("{}", sum_of_squares(3));
}
```

The result is 14: 1 + 4 + 9.

## Remember

- The last expression of a function, without a semicolon, is its answer.
- `if` gives a value, and its condition is always a `bool`.
- `1..5` leaves 5 out, `1..=5` includes it.
- A result you build up in a loop is declared before it, with `let mut`.

The next lesson is about ownership, the thing that sets Rust apart from other languages.
