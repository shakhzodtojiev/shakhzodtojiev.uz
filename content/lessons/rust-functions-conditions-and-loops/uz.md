Birinchi darsda hamma kod `main` ichida edi. Bu darsda uni funksiyalarga ajratamiz, shartga qarab yo‘l tanlaymiz va bir ishni sikl bilan takrorlaymiz.

## Funksiya

Funksiya nomlangan kod bo‘lagi: qiymat oladi, ish bajaradi va javob qaytaradi.

```rust
fn double(n: i32) -> i32 {
    n * 2
}

fn main() {
    println!("{}", double(4));
    println!("{}", double(21));
}
```

- `n: i32` funksiya oladigan qiymat. Funksiyada turlar doim yoziladi.
- `-> i32` qanday turdagi javob qaytishini bildiradi. Hech narsa qaytarmasa, bu qism yozilmaydi.
- Oxirgi `n * 2` qatorida nuqtali vergul yo‘q. Shuning uchun u funksiyaning javobi bo‘ladi.

Nuqtali vergul qo‘yib yuborish eng ko‘p uchraydigan xato:

```rust error
fn double(n: i32) -> i32 {
    n * 2;
}

fn main() {
    println!("{}", double(4));
}
```

Kompilyator `expected i32, found ()` deydi va `remove this semicolon to return this value` deb aniq joyini ko‘rsatadi. `()` “hech narsa” degani: nuqtali vergul javobni tashlab yubordi.

Funksiyadan oldinroq chiqib ketish uchun `return` bor: `return 0;`.

## Shart

```rust
fn ticket(age: u32) -> u32 {
    if age < 7 {
        0
    } else if age < 18 {
        15_000
    } else {
        30_000
    }
}

fn main() {
    println!("Bola: {} so‘m", ticket(5));
    println!("O‘quvchi: {} so‘m", ticket(14));
    println!("Katta: {} so‘m", ticket(30));
}
```

`if` ham qiymat beradi, shuning uchun uning natijasi to‘g‘ridan to‘g‘ri funksiya javobi bo‘ldi. Sonlardagi `_` faqat o‘qishga qulaylik uchun.

Shart doim `bool` bo‘lishi kerak: `if age {` deb yozib bo‘lmaydi. Taqqoslash belgilari `==`, `!=`, `<`, `<=`, `>`, `>=`. Shartlarni `&&` (va), `||` (yoki), `!` (emas) bilan birlashtirasiz.

## Sikllar

Necha marta takrorlash ma’lum bo‘lsa, `for`:

```rust
fn main() {
    for n in 1..=5 {
        println!("{n} x 7 = {}", n * 7);
    }
}
```

`1..=5` birdan beshgacha, 5 ham kiradi. `1..5` deb yozilsa, 5 kirmaydi.

Shart to‘g‘ri bo‘lib turguncha takrorlash uchun `while`:

```rust
fn main() {
    let mut money = 100;
    let mut years = 0;
    while money < 200 {
        money += money / 10;
        years += 1;
    }
    println!("{years} yilda {money} bo‘ldi");
}
```

`money += 10` bu `money = money + 10` ning qisqasi. `loop` esa to‘xtamaydigan sikl, undan `break` bilan chiqasiz.

## Hammasi birga

Bir nechta sonning yig‘indisi. `total` sikldan tashqarida turadi, aks holda har aylanishda noldan boshlanardi:

```rust
fn sum_of_squares(n: u32) -> u32 {
    let mut total = 0;
    for i in 1..=n {
        total += i * i;
    }
    total
}

fn main() {
    println!("{}", sum_of_squares(3));
}
```

Natija 14: 1 + 4 + 9.

## Esda qolsin

- Funksiyaning oxirgi ifodasi nuqtali vergulsiz yozilsa, u javob bo‘ladi.
- `if` qiymat beradi, sharti esa doim `bool`.
- `1..5` da 5 yo‘q, `1..=5` da bor.
- Yig‘iladigan natija sikldan oldin `let mut` bilan ochiladi.

Keyingi darsda Rust’ni boshqa tillardan ajratib turadigan narsani, egalikni ko‘ramiz.
