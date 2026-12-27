enum Payment {
    Cash(u32),
    Card { amount: u32, fee: u32 },
    Free,
}

fn total(payment: Payment) -> u32 {
    match payment {
        Payment::Cash(amount) => amount,
        Payment::Card { amount, fee } => amount + fee,
        Payment::Free => 0,
    }
}

fn main() {
    println!("{}", total(Payment::Cash(500)));
    println!("{}", total(Payment::Card { amount: 500, fee: 10 }));
}
