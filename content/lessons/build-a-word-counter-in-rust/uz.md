Kursning oxirgi darsi. Shu paytgacha o‘rganganlaringizni birlashtirib, foydali terminal dasturi yozasiz: u matn faylini ochadi, qator va so‘zlarni sanaydi, eng ko‘p uchragan uchtasini ko‘rsatadi.

Bu darsga kompyuteringizda Rust kerak bo‘ladi, o‘rnatish 1-darsda. Hozircha o‘rnatmagan bo‘lsangiz, matnni o‘qib, pastdagi mashqlarni brauzerda bajaravering: dasturning asosiy bo‘laklari o‘sha yerda.

## Avval ikkita yangi narsa

**Vec** bir turdagi qiymatlar ro‘yxati, u o‘sishi mumkin:

```rust
fn main() {
    let mut prices = vec![12, 7, 30];
    prices.push(5);
    println!("{} ta, birinchisi {}", prices.len(), prices[0]);

    let cheap: Vec<i32> = prices.iter().copied().filter(|price| *price < 15).collect();
    println!("{cheap:?}");

    let total: i32 = prices.iter().sum();
    println!("{total}");
}
```

`iter()` ro‘yxatni bittadan ko‘rib chiqadi, `filter` shartga mosini qoldiradi, `collect` natijani yangi ro‘yxatga yig‘adi. `copied()` havolalar o‘rniga sonlarning o‘zini beradi.

**HashMap** kalit bo‘yicha qiymat saqlaydi, lug‘atga o‘xshaydi. Bizda kalit so‘z, qiymat esa u necha marta uchragani:

```rust
use std::collections::HashMap;

fn main() {
    let mut counts = HashMap::new();
    for word in ["non", "choy", "non"] {
        *counts.entry(word).or_insert(0) += 1;
    }
    println!("{}", counts["non"]);
    println!("{:?}", counts.get("sut"));
}
```

`entry(word).or_insert(0)` so‘z hali yo‘q bo‘lsa, uni nol bilan qo‘shadi va qiymatiga `&mut` havola beradi. `get` esa `Option` qaytaradi, chunki so‘z topilmasligi mumkin.

## Loyihani yarating

```bash
cargo new sanoq
cd sanoq
```

`src/main.rs` ichini butunlay shu kod bilan almashtiring:

```rust
use std::collections::HashMap;
use std::process::ExitCode;
use std::{env, fs};

fn count_words(text: &str) -> HashMap<String, usize> {
    let mut counts = HashMap::new();
    for word in text.split_whitespace() {
        let word = word.trim_matches(|c: char| !c.is_alphanumeric()).to_lowercase();
        if !word.is_empty() {
            *counts.entry(word).or_insert(0) += 1;
        }
    }
    counts
}

fn main() -> ExitCode {
    let Some(path) = env::args().nth(1) else {
        eprintln!("Fayl nomini bering: sanoq matn.txt");
        return ExitCode::FAILURE;
    };
    let text = match fs::read_to_string(&path) {
        Ok(text) => text,
        Err(error) => {
            eprintln!("{path} ochilmadi: {error}");
            return ExitCode::FAILURE;
        }
    };

    println!("Qatorlar: {}", text.lines().count());
    println!("So‘zlar: {}", text.split_whitespace().count());

    let mut words: Vec<(String, usize)> = count_words(&text).into_iter().collect();
    words.sort_by(|a, b| b.1.cmp(&a.1).then(a.0.cmp(&b.0)));
    println!("Eng ko‘p uchragan so‘zlar:");
    for (word, count) in words.iter().take(3) {
        println!("{count:>4}  {word}");
    }
    ExitCode::SUCCESS
}
```

Yangi joylari:

- `env::args()` buyruq yonida yozilgan so‘zlarni beradi. Nolinchisi dasturning nomi, shuning uchun `nth(1)` olinadi.
- `let Some(path) = ... else { ... }` “qiymat bo‘lsa ol, bo‘lmasa shu yerdan chiq” degani.
- `eprintln!` xatolar uchun alohida yo‘lga yozadi. Dastur natijasini faylga yo‘naltirsangiz, xato xabari unga aralashmaydi.
- `ExitCode` boshqa dasturlarga ish bitgan yoki bitmaganini bildiradi.
- `trim_matches` so‘z chetidagi nuqta va vergulni olib tashlaydi, `to_lowercase` esa “Kitob” va “kitob”ni bitta so‘z qiladi.
- `sort_by` avval soni, keyin alifbo bo‘yicha tartiblaydi. HashMap’ning o‘z tartibi yo‘q.

## Ishga tushiring

Loyiha papkasida `matn.txt` faylini yarating:

```text
Bugun havo yaxshi.
Bugun kitob o‘qiyman, ertaga ham kitob o‘qiyman.
Kitob yaxshi do‘st.
```

Dasturga berilgan so‘zlar `--` dan keyin yoziladi:

```bash
cargo run -- matn.txt
```

```text
Qatorlar: 3
So‘zlar: 13
Eng ko‘p uchragan so‘zlar:
   3  kitob
   2  bugun
   2  o‘qiyman
```

Endi yo‘q faylni berib ko‘ring: `cargo run -- yoq.txt`. Dastur yiqilmaydi, sababini aytadi.

## Test yozing

Testlar kodni o‘zgartirganda eski ish buzilmaganini ko‘rsatadi. `src/main.rs` oxiriga qo‘shing:

```rust
#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn counts_the_same_word_once() {
        let counts = count_words("Olma, nok va olma.");
        assert_eq!(counts["olma"], 2);
        assert_eq!(counts["nok"], 1);
        assert_eq!(counts.len(), 3);
    }

    #[test]
    fn empty_text_has_no_words() {
        assert!(count_words(" ... ").is_empty());
    }
}
```

```bash
cargo test
```

Natijada `2 passed` chiqadi. `#[cfg(test)]` bu qism oddiy dasturga kirmasligini bildiradi. `assert_eq!` ikki qiymat teng bo‘lmasa, testni yiqitadi va ikkalasini ko‘rsatadi.

## Dasturni tayyor qiling

```bash
cargo build --release
```

Tayyor fayl `target/release/sanoq`, Windows’da `sanoq.exe`. Uni xuddi shu tizimli boshqa kompyuterga ko‘chirsangiz, Rust o‘rnatilmagan bo‘lsa ham ishlaydi. O‘zingizda istalgan papkadan chaqirish uchun:

```bash
cargo install --path .
sanoq matn.txt
```

## Endi nima qilasiz?

- Dasturga o‘zingiz bir narsa qo‘shing: nechta so‘z ko‘rsatishni tanlash yoki qisqa so‘zlarni tashlab ketish.
- [Rust kitobini](https://doc.rust-lang.uz/book/) o‘qing. Uni rust-lang.uz jamoasi o‘zbekchaga tarjima qilgan.
- [Hissa qo‘shing](/contribute) bo‘limida birinchi open source ishingizni tanlang.

## Esda qolsin

- `Vec` ro‘yxat, `HashMap` esa kalit va qiymat juftlari.
- Tashqaridan keladigan hamma narsa, ya’ni fayl nomi va faylning o‘zi, yo‘q bo‘lishi mumkin. Turlar buni eslatib turadi.
- Hisobni alohida funksiyaga chiqarsangiz, uni sinash oson.
- `cargo build --release` bitta tayyor fayl beradi.

Kurs tugadi! Mashqlardan keyin dars testini, so‘ng butun kurs bo‘yicha yakuniy testni yeching.
