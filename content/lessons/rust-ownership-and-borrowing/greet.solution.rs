fn greet(name: &str) -> String {
    format!("Salom, {name}!")
}

fn main() {
    let name = String::from("Ali");
    println!("{}", greet(&name));
    println!("{}", greet(&name));
}
