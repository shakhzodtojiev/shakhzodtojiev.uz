struct Rectangle {
    width: u32,
    height: u32,
}

impl Rectangle {
    fn area(&self) -> u32 {
        self.width * self.height
    }

    fn is_square(&self) -> bool {
        self.width == self.height
    }
}

fn main() {
    let room = Rectangle { width: 3, height: 4 };
    println!("{} {}", room.area(), room.is_square());
}
