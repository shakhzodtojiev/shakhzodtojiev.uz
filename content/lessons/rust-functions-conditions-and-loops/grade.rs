fn grade(score: u32) -> u32 {
    if score >= 86 {
        5
    } else {
        2
    }
}

fn main() {
    println!("{}", grade(90));
    println!("{}", grade(75));
}
