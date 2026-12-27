Foydalanuvchi son o‘rniga harf yozadi, qidirilgan narsa topilmaydi, fayl ochilmaydi. Ko‘p tillarda bunday holat dasturni kutilmaganda to‘xtatadi. Rust’da esa “javob bo‘lmasligi mumkin” degani turning o‘zida yozilgan, shuning uchun uni unutib bo‘lmaydi.

## Option: bor yoki yo‘q

Rust’da `null` yo‘q. Uning o‘rnida o‘tgan darsdagidek oddiy enum bor: qiymat bo‘lsa `Some(qiymat)`, bo‘lmasa `None`.

```rust
fn find_price(name: &str) -> Option<u32> {
    match name {
        "non" => Some(4_000),
        "sut" => Some(14_000),
        _ => None,
    }
}

fn main() {
    match find_price("non") {
        Some(price) => println!("{price} so‘m"),
        None => println!("Bunday mahsulot yo‘q"),
    }
}
```

`find_price("non") + 100` deb yozib bo‘lmaydi: `Option<u32>` son emas. Avval ichida qiymat borligini tekshirasiz.

Tekshirishning qisqa yo‘llari ham bor:

```rust
fn find_price(name: &str) -> Option<u32> {
    if name == "non" { Some(4_000) } else { None }
}

fn main() {
    // Faqat bir holat kerak bo‘lsa
    if let Some(price) = find_price("non") {
        println!("Topildi: {price}");
    }

    // Yo‘q bo‘lsa, o‘rniga boshqa qiymat
    let price = find_price("choy").unwrap_or(0);
    println!("{price}");
}
```

## Result: natija yoki xato

Sababi ham muhim bo‘lsa, `Result` ishlatiladi: `Ok(natija)` yoki `Err(xato)`. Matnni songa aylantiradigan `parse` aynan shuni qaytaradi:

```rust
fn main() {
    let answers = ["42", "besh", "-7"];
    for text in answers {
        match text.parse::<u32>() {
            Ok(number) => println!("{text}: son, ikki barobari {}", number * 2),
            Err(error) => println!("{text}: xato, {error}"),
        }
    }
}
```

`parse::<u32>()` qaysi turga aylantirishni aytadi. `-7` ham xato berdi, chunki `u32` manfiy bo‘lmaydi.

O‘zingiz ham xato qaytarasiz:

```rust
fn split_bill(total: u32, people: u32) -> Result<u32, String> {
    if people == 0 {
        return Err(String::from("odam soni nol bo‘lmasin"));
    }
    Ok(total / people)
}

fn main() {
    println!("{:?}", split_bill(90_000, 3));
    println!("{:?}", split_bill(90_000, 0));
}
```

## ? belgisi: xatoni yuqoriga uzatish

Bir nechta qadamning har biri xato berishi mumkin bo‘lsa, har safar `match` yozish uzun chiqadi. `?` buni qisqartiradi: `Ok` bo‘lsa ichidagi qiymatni oladi, `Err` bo‘lsa funksiyadan shu xato bilan darhol chiqadi.

```rust
use std::num::ParseIntError;

fn area(width: &str, height: &str) -> Result<u32, ParseIntError> {
    let width: u32 = width.trim().parse()?;
    let height: u32 = height.trim().parse()?;
    Ok(width * height)
}

fn main() {
    println!("{:?}", area("3", " 4 "));
    println!("{:?}", area("3", "to‘rt"));
}
```

`?` faqat o‘zi ham `Result` (yoki `Option`) qaytaradigan funksiyada ishlaydi. `trim()` matn chetidagi bo‘sh joylarni olib tashlaydi.

Xato turini almashtirish kerak bo‘lsa, `map_err` bor:

```rust
fn read_age(text: &str) -> Result<u32, String> {
    let age: u32 = text.trim().parse().map_err(|_| format!("{text} son emas"))?;
    Ok(age)
}

fn main() {
    println!("{:?}", read_age("20"));
    println!("{:?}", read_age("yigirma"));
}
```

`|_| ...` kichik nomsiz funksiya. `_` “kelgan xatoning o‘zi menga kerak emas” degani.

## unwrap haqida

`unwrap()` ichidagi qiymatni oladi, qiymat bo‘lmasa dasturni to‘xtatadi:

```rust
fn main() {
    let number: u32 = "42".parse().unwrap();
    println!("{number}");
}
```

Tajriba qilayotganda qulay. Odamlar ishlatadigan dasturda esa foydalanuvchidan yoki fayldan kelgan ma’lumotga `unwrap()` qo‘ymang: bitta noto‘g‘ri harf dasturni yiqitadi.

## Qaysi birini tanlash kerak

| Holat | Tur |
| --- | --- |
| javob bo‘lmasligi oddiy hol, masalan qidiruv | `Option` |
| nega bo‘lmagani ham muhim | `Result` |
| dasturdagi xato, davom etib bo‘lmaydi | `panic!` |

## Esda qolsin

- `Option` qiymat bor yoki yo‘qligini, `Result` natija yoki xatoni bildiradi.
- Kompilyator ikkala holatni ham ko‘rib chiqishni talab qiladi.
- `?` xatoni chaqirgan funksiyaga uzatadi.
- `unwrap()` tajriba uchun, tashqaridan kelgan ma’lumot uchun emas.

Oxirgi darsda hammasini birlashtirib, matndagi so‘zlarni sanaydigan haqiqiy terminal dasturini yozamiz.
