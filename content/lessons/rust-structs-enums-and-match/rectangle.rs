struct Rectangle {
    width: u32,
    height: u32,
}

impl Rectangle {
    fn area(&self) -> u32 {
        self.width
    }

    fn is_square(&self) -> bool {
        false
    }
}

fn main() {
    let room = Rectangle { width: 3, height: 4 };
    println!("{} {}", room.area(), room.is_square());
}
