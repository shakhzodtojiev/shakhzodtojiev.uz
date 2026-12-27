fn parse_age(text: &str) -> Result<u32, String> {
    let age: u32 = text.trim().parse().map_err(|_| String::from("?"))?;
    Ok(age)
}

fn main() {
    println!("{:?}", parse_age(" 20 "));
    println!("{:?}", parse_age("yosh"));
    println!("{:?}", parse_age("900"));
}
