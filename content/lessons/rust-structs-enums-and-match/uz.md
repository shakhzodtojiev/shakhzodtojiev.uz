Shu paytgacha tayyor turlardan foydalandik: son, matn, `bool`. Haqiqiy dasturda esa “kitob”, “buyurtma”, “to‘lov holati” kabi narsalar bo‘ladi. Bu darsda ular uchun o‘z turlaringizni yaratasiz.

## struct: bir nechta qiymat birga

```rust
struct Book {
    title: String,
    pages: u32,
    read: bool,
}

fn main() {
    let mut book = Book {
        title: String::from("O‘tkan kunlar"),
        pages: 400,
        read: false,
    };
    book.read = true;
    println!("{}, {} bet, o‘qilgan: {}", book.title, book.pages, book.read);
}
```

`struct` qanday maydonlar borligini aytadi, keyin undan istalgancha qiymat yasaysiz. Maydonga nuqta orqali yetasiz.

## impl: turning o‘z funksiyalari

```rust
struct Book {
    title: String,
    pages: u32,
}

impl Book {
    fn new(title: &str, pages: u32) -> Book {
        Book { title: title.to_string(), pages }
    }

    fn is_long(&self) -> bool {
        self.pages > 300
    }

    fn add_pages(&mut self, more: u32) {
        self.pages += more;
    }
}

fn main() {
    let mut book = Book::new("Rust daftarim", 290);
    println!("{}", book.is_long());
    book.add_pages(50);
    println!("{}: {}", book.title, book.is_long());
}
```

- `&self` qiymatni faqat o‘qiydi, `&mut self` o‘zgartiradi. Bu o‘tgan darsdagi havolalarning o‘zi.
- `new` da `self` yo‘q, shuning uchun u `Book::new(...)` deb chaqiriladi. Bu maxsus so‘z emas, shunchaki odat.
- `pages` maydoni va o‘zgaruvchi nomi bir xil bo‘lgani uchun `pages: pages` o‘rniga `pages` yozildi.

## enum: bir nechta variantdan biri

Buyurtma yo yangi, yo yo‘lda, yo yetkazilgan. Bir vaqtda ikkitasi bo‘lmaydi. Bunday narsa uchun `enum` bor:

```rust
enum Order {
    New,
    OnTheWay { days: u32 },
    Delivered,
}

fn describe(order: &Order) -> String {
    match order {
        Order::New => String::from("Qabul qilindi"),
        Order::OnTheWay { days } => format!("{days} kunda yetib boradi"),
        Order::Delivered => String::from("Yetkazildi"),
    }
}

fn main() {
    println!("{}", describe(&Order::New));
    println!("{}", describe(&Order::OnTheWay { days: 2 }));
    println!("{}", describe(&Order::Delivered));
}
```

Variant o‘zi bilan ma’lumot ham olib yurishi mumkin: “yo‘lda” holatida necha kun qolgani bor, qolganlarida bu ma’nosiz.

## match: hamma holatni ko‘rib chiqish

`match` qiymatni variantlar bilan solishtiradi va mos kelganini bajaradi. Eng foydali tomoni: birorta variantni unutib qo‘ysangiz, dastur yig‘ilmaydi.

```rust error
enum Light {
    Red,
    Yellow,
    Green,
}

fn can_go(light: Light) -> bool {
    match light {
        Light::Red => false,
        Light::Green => true,
    }
}

fn main() {
    println!("{}", can_go(Light::Yellow));
}
```

Xato aniq: `non-exhaustive patterns: Light::Yellow not covered`. Ertaga enumga yangi variant qo‘shsangiz, kompilyator uni qayerlarda hisobga olish kerakligini o‘zi ko‘rsatadi.

`match` sonlar bilan ham ishlaydi. `_` “qolgan hammasi” degani:

```rust
fn day_kind(day: u32) -> &'static str {
    match day {
        1..=5 => "ish kuni",
        6 | 7 => "dam olish kuni",
        _ => "bunday kun yo‘q",
    }
}

fn main() {
    println!("{}", day_kind(3));
    println!("{}", day_kind(7));
    println!("{}", day_kind(9));
}
```

`&'static str` dastur ichida doim turadigan tayyor matnni bildiradi.

## derive: tayyor imkoniyatlar

O‘z turingizni ekranga chiqarish yoki solishtirish uchun `struct` yoki `enum` ustiga bitta qator qo‘shasiz:

```rust
#[derive(Debug, Clone, PartialEq)]
struct Point {
    x: i32,
    y: i32,
}

fn main() {
    let a = Point { x: 1, y: 2 };
    let b = a.clone();
    println!("{a:?}");
    println!("{}", a == b);
}
```

`Debug` qiymatni `{:?}` bilan chiqaradi, `Clone` nusxa olishga, `PartialEq` esa `==` bilan solishtirishga ruxsat beradi.

## Esda qolsin

- `struct` qiymatlarni birga saqlaydi, `enum` variantlardan bittasini tanlaydi.
- Turga tegishli funksiyalar `impl` ichida yoziladi.
- `match` hamma variantni ko‘rib chiqishni talab qiladi.
- `#[derive(Debug)]` ni o‘z turlaringizga qo‘shib yuring, xato qidirishda asqotadi.

Keyingi darsda ikkita tayyor enum bilan tanishamiz: `Option` va `Result`. Rust xatolar bilan shular orqali ishlaydi.
