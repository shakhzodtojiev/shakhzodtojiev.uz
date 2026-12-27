Rust tez ishlaydigan va xotira xatolarini oldindan ushlaydigan dasturlash tili. Unda brauzer qismlari, serverlar, terminal dasturlari va operatsion tizim kodlari yoziladi. Bu kursda uni noldan boshlaymiz.

Boshlash uchun hech narsa o‘rnatish shart emas: dars oxiridagi laboratoriyada kodni shu sahifaning o‘zida ishlatasiz.

## Birinchi dastur

```rust
fn main() {
    println!("Salom, Rust!");
}
```

- `fn main()` dasturning boshlanish joyi. Rust dasturni doim shu funksiyadan boshlaydi.
- `println!` matnni ekranga chiqaradi. Oxiridagi `!` bu makros ekanini bildiradi: hozircha uni funksiya kabi ishlatavering.
- Har bir buyruq nuqtali vergul `;` bilan tugaydi.

## O‘zgaruvchilar

Qiymatga `let` bilan nom beriladi. Matn ichidagi `{}` o‘rniga qiymat tushadi, nomni qavs ichiga yozsa ham bo‘ladi:

```rust
fn main() {
    let shahar = "Toshkent";
    let harorat = 34;
    println!("{shahar}: {harorat} daraja");
    println!("Ertaga {} daraja", harorat + 2);
}
```

Rust’da o‘zgaruvchi odatda **o‘zgarmaydi**. Bu kod ishga tushmaydi:

```rust error
fn main() {
    let ball = 10;
    ball = 15;
    println!("{ball}");
}
```

Kompilyator, ya’ni kodni dasturga aylantiradigan vosita, xatoni ishga tushirishdan oldin ko‘rsatadi: `cannot assign twice to immutable variable`. Yonida maslahat ham bor: `consider making this binding mutable`. Qiymat o‘zgarishi kerak bo‘lsa, `mut` yozasiz:

```rust
fn main() {
    let mut ball = 10;
    println!("Oldin: {ball}");
    ball = 15;
    println!("Keyin: {ball}");
}
```

Nega shunday? Katta dasturda qaysi qiymat o‘zgarishi mumkinligi bir qarashda ko‘rinadi, qolganlari esa kutilmaganda o‘zgarib qolmaydi.

## Turlar

Har bir qiymatning turi bor. Ko‘pincha Rust uni o‘zi aniqlaydi, xohlasangiz o‘zingiz yozasiz:

| Tur | Nima | Misol |
| --- | --- | --- |
| `i32` | butun son | `let yosh: i32 = 20;` |
| `u32` | manfiy bo‘lmagan butun son | `let soni: u32 = 3;` |
| `f64` | kasr son | `let narx: f64 = 12.5;` |
| `bool` | rost yoki yolg‘on | `let ochiq = true;` |
| `&str` | matn | `let ism = "Ali";` |

Rust turlarni o‘zi aralashtirmaydi. Butun sonni kasr songa ko‘paytirish uchun uni avval `as` bilan aylantirasiz:

```rust
fn main() {
    let soni = 3;
    let narx = 12.5;
    let jami = soni as f64 * narx;
    println!("Jami: {jami}");
    println!("7 / 2 = {}", 7 / 2);
    println!("7.0 / 2.0 = {}", 7.0 / 2.0);
}
```

`7 / 2` natijasi 3: butun sonlarni bo‘lganda kasr qismi tashlab yuboriladi.

## Kompyuteringizga o‘rnatish

O‘z dasturlaringizni yozish uchun Rust’ni o‘rnatasiz. [Rasmiy sahifa](https://www.rust-lang.org/tools/install) tizimingizga mos yo‘lni ko‘rsatadi. macOS va Linux’da bitta buyruq yetadi:

```bash
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
```

Terminalni qayta oching va yangi loyiha yarating:

```bash
cargo new salom
cd salom
cargo run
```

`cargo` Rust’ning asosiy yordamchisi: loyiha yaratadi, kodni yig‘adi, ishga tushiradi va kutubxonalarni yuklaydi. Kod `src/main.rs` faylida turadi, `cargo run` uni yig‘ib, darhol ishlatadi.

## Xatodan qo‘rqmang

Rust’ni o‘rganayotganda kompilyator bilan ko‘p “bahslashasiz”. Xabarni boshidan o‘qing: birinchi qator nima xato ekanini, `-->` qaysi qatorda ekanini, `help:` esa qanday tuzatishni aytadi.

## Esda qolsin

- Dastur `fn main()` dan boshlanadi.
- `let` qiymatga nom beradi, u o‘zgarishi kerak bo‘lsa, `let mut` yoziladi.
- Turlar o‘zidan o‘zi aralashmaydi, `as` bilan aylantiriladi.
- `cargo run` loyihani yig‘ib, ishga tushiradi.

Endi pastdagi mashqlarni bajaring. Keyingi darsda funksiyalar, shartlar va sikllarni o‘rganamiz.
