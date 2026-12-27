fn grade(score: u32) -> u32 {
    if score >= 86 {
        5
    } else if score >= 71 {
        4
    } else if score >= 56 {
        3
    } else {
        2
    }
}

fn main() {
    println!("{}", grade(90));
    println!("{}", grade(75));
}
