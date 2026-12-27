enum Payment {
    Cash(u32),
    Card { amount: u32, fee: u32 },
    Free,
}

fn total(payment: Payment) -> u32 {
    match payment {
        _ => 0,
    }
}

fn main() {
    println!("{}", total(Payment::Cash(500)));
    println!("{}", total(Payment::Card { amount: 500, fee: 10 }));
}
