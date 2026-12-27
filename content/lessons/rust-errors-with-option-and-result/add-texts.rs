use std::num::ParseIntError;

fn add_texts(a: &str, b: &str) -> Result<i32, ParseIntError> {
    let a: i32 = a.parse().unwrap();
    let b: i32 = b.parse().unwrap();
    Ok(a + b)
}

fn main() {
    println!("{:?}", add_texts("2", "3"));
    println!("{:?}", add_texts("2", "uch"));
}
