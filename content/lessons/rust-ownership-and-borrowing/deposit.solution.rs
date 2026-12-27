fn deposit(balance: &mut i32, amount: i32) {
    if amount > 0 {
        *balance += amount;
    }
}

fn main() {
    let mut balance = 100;
    deposit(&mut balance, 50);
    println!("{balance}");
}
