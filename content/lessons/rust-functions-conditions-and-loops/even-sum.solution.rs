fn even_sum(n: u32) -> u32 {
    let mut total = 0;
    for i in 1..=n {
        if i % 2 == 0 {
            total += i;
        }
    }
    total
}

fn main() {
    println!("{}", even_sum(10));
}
