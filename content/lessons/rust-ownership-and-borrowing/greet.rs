fn greet(name: String) -> String {
    format!("Salom, {name}!")
}

fn main() {
    let name = String::from("Ali");
    println!("{}", greet(name));
    println!("{}", greet(name));
}
