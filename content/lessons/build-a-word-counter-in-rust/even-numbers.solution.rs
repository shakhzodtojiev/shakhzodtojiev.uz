fn even_numbers(numbers: &[i32]) -> Vec<i32> {
    let mut found = Vec::new();
    for number in numbers {
        if number % 2 == 0 {
            found.push(*number);
        }
    }
    found
}

fn main() {
    println!("{:?}", even_numbers(&[1, 2, 3, 4]));
}
