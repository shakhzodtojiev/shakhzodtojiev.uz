#[derive(Debug)]
enum Light {
    Red,
    Yellow,
    Green,
}

fn next(light: Light) -> Light {
    match light {
        Light::Red => Light::Green,
    }
}

fn main() {
    println!("{:?}", next(Light::Red));
}
