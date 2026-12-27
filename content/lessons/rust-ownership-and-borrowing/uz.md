Egalik Rust’ning eng muhim g‘oyasi. U tufayli Rust xotirani o‘zi tozalaydi, buning uchun Python yoki Java’dagi kabi alohida “axlat yig‘uvchi” ham, C’dagi kabi qo‘lda bo‘shatish ham kerak emas. Avvaliga g‘alati tuyuladi, qoidasi esa bor-yo‘g‘i uchta:

1. Har bir qiymatning bitta egasi bor.
2. Bir vaqtda ega faqat bitta bo‘ladi.
3. Ega o‘z blokidan, ya’ni `{ }` dan chiqqanda qiymat xotiradan o‘chadi.

## Qiymat egasini almashtiradi

`String` o‘sadigan, xotirada alohida turadigan matn. Uni boshqa nomga bersangiz, egasi almashadi:

```rust error
fn main() {
    let first = String::from("Navoiy");
    let second = first;
    println!("{first} {second}");
}
```

Xato: `borrow of moved value: first`. Qiymat `second` ga **ko‘chdi**, `first` esa endi bo‘sh nom. Ikkalasi ham ega bo‘lib qolganida, Rust bitta xotirani ikki marta bo‘shatgan bo‘lardi.

Sonlar, `bool` va `char` kabi kichik qiymatlar ko‘chmaydi, nusxalanadi. Shuning uchun `let b = a;` dan keyin ikkala son ham ishlayveradi.

Funksiyaga berish ham ko‘chirishdir:

```rust error
fn show(text: String) {
    println!("{text}");
}

fn main() {
    let city = String::from("Buxoro");
    show(city);
    println!("{city}");
}
```

## Qarzga berish

Ko‘pincha funksiya qiymatni faqat ko‘rib chiqishi kerak, unga ega bo‘lishi shart emas. `&` bilan qiymatni qarzga berasiz: bu **havola** deyiladi.

```rust
fn show(text: &str) {
    println!("{text}");
}

fn main() {
    let city = String::from("Buxoro");
    show(&city);
    show("Xiva");
    println!("{city} hali ham meniki");
}
```

Funksiya matnni faqat o‘qisa, turini `&str` deb yozing. Unga `&String` ham, qo‘shtirnoq ichidagi tayyor matn ham to‘g‘ri keladi.

Haqiqiy nusxa kerak bo‘lsa, `clone()` bor: `let second = first.clone();`. U xotirada yangi matn yaratadi, shuning uchun xatoni yo‘qotish uchun emas, nusxa rostdan kerak bo‘lganda ishlating.

## O‘zgartirish uchun qarz

Oddiy havola orqali qiymatni o‘zgartirib bo‘lmaydi. Buning uchun `&mut` kerak:

```rust
fn add_title(name: &mut String) {
    name.push_str(" aka");
}

fn raise(price: &mut u32) {
    *price += 500;
}

fn main() {
    let mut name = String::from("Sardor");
    add_title(&mut name);
    println!("{name}");

    let mut price = 3_000;
    raise(&mut price);
    println!("{price}");
}
```

`mut` uch joyda ko‘rinadi: o‘zgaruvchining o‘zida, funksiya turida va chaqirishda. `*price` “havola ko‘rsatayotgan qiymat” degani.

Bu yerda bitta qat’iy qoida bor: bir vaqtda yoki **istalgancha oddiy havola**, yoki **bitta `&mut`**. Ikkalasi birga bo‘lmaydi:

```rust error
fn main() {
    let mut name = String::from("Sardor");
    let look = &name;
    name.push_str(" aka");
    println!("{look}");
}
```

`look` matnga qarab turganda matn o‘zgarsa, havola eskirib qolishi mumkin edi. Boshqa tillarda bunday xato dastur ishlayotganda chiqadi, Rust esa uni ishga tushirmasdan ushlaydi.

## Qaysi birini yozaman?

| Funksiya nima qiladi | Yozilishi |
| --- | --- |
| faqat o‘qiydi | `&str`, `&i32` |
| o‘zgartiradi | `&mut String` |
| o‘ziniki qilib oladi | `String` |

Ikkilansangiz, birinchisidan boshlang.

## Esda qolsin

- `String` boshqa nomga yoki funksiyaga berilsa, ko‘chadi. Sonlar nusxalanadi.
- `&` qarzga beradi: ko‘rish mumkin, egasi o‘zgarmaydi.
- `&mut` o‘zgartirishga ruxsat beradi, bir vaqtda faqat bittasi bo‘ladi.
- Matnni o‘qiydigan funksiya `&str` olsin.

Keyingi darsda o‘z turlaringizni yaratasiz: `struct` va `enum`.
