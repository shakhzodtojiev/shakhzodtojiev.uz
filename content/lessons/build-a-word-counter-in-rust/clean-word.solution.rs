fn clean_word(word: &str) -> String {
    word.trim_matches(|c: char| !c.is_alphanumeric()).to_lowercase()
}

fn main() {
    println!("{}", clean_word("Kitob,"));
}
