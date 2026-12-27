fn half(n: i32) -> Option<i32> {
    Some(n / 2)
}

fn main() {
    println!("{:?}", half(8));
    println!("{:?}", half(7));
}
