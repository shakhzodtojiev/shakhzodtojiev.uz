"""Kod va parolni tiklash xatlari. Pochta .env da sozlanmagan bo'lsa, hech narsa yuborilmaydi."""

import logging
from threading import Thread

from django.conf import settings
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode

log = logging.getLogger(__name__)

# Foydalanuvchi yozgan matn (ismi) xatga qo'shilmaydi: birov begona odamga o'z gapini yubormasin.
RESET = {
    "uz": (
        "shakhzodtojiev.uz: parolni yangilash",
        "“{username}” hisobi uchun yangi parol qo‘yish havolasi:\n{link}\n\n"
        "Havola bir soat ishlaydi. Buni siz so‘ramagan bo‘lsangiz, xatni o‘chirib tashlang, parolingiz o‘zgarmaydi.\n",
        "/parol/{uid}/{token}",
    ),
    "en": (
        "shakhzodtojiev.uz: reset your password",
        "Set a new password for the account “{username}” here:\n{link}\n\n"
        "The link works for one hour. If you didn’t ask for this, delete the email and your password stays the same.\n",
        "/en/password/{uid}/{token}",
    ),
}

CODE = {
    "uz": (
        "{code}: shakhzodtojiev.uz uchun kod",
        "Kodingiz: {code}\n\n"
        "Uni kod so‘ralgan sahifaga yozing. Kod 10 daqiqa ishlaydi, uni hech kimga bermang.\n\n"
        "Buni siz so‘ramagan bo‘lsangiz, xatni o‘chirib tashlang.\n",
    ),
    "en": (
        "{code} is your code for shakhzodtojiev.uz",
        "Your code: {code}\n\n"
        "Enter it on the page that asked for it. It works for 10 minutes. Don’t share it with anyone.\n\n"
        "If you didn’t ask for this, delete the email.\n",
    ),
}


def deliver(subject, body, address):
    try:
        send_mail(subject, body, None, [address])
    except Exception as error:
        # Xatoning matnida manzil bo'lishi mumkin, shuning uchun logga faqat turi yoziladi.
        log.error("Xat ketmadi: %s", type(error).__name__)


def send(subject, body, address):
    # Javob vaqti hisob bor-yo'qligini bildirib qo'ymasligi uchun xat alohida ketadi.
    Thread(target=deliver, args=(subject, body, address), daemon=True).start()


def send_reset(user, lang):
    subject, body, path = RESET[lang]
    uid = urlsafe_base64_encode(force_bytes(user.pk))
    link = settings.PUBLIC_URL + path.format(uid=uid, token=default_token_generator.make_token(user))
    send(subject, body.format(username=user.username, link=link), user.email)


def send_code(address, code, lang):
    subject, body = CODE[lang]
    send(subject.format(code=code), body.format(code=code), address)
