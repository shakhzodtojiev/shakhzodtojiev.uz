from django.contrib.auth.backends import ModelBackend
from django.contrib.auth.models import User
from django.db.models import Count, Q


def find_user(login):
    """Login yoki email bo'yicha hisob.

    Email bir nechta hisobda yozilgan bo'lishi mumkin. Avval admin, keyin emailni tasdiqlagan odam, keyin eng eski
    hisob olinadi: begona odam birovning emaili bilan hisob ochib, uning kirishini to'sib qo'yolmaydi.
    """
    login = login.strip()
    # Baza "ı" va "i" ni teng deb biladi, urinishlar sanog'i esa yo'q. Shuning uchun faqat lotin yozuvi o'tadi.
    if not login or not login.isascii():
        return None
    if user := User.objects.filter(username__iexact=login).first():
        return user
    if "@" not in login:
        return None
    confirmed = Q(identities__provider="email", identities__subject=login.lower())
    users = User.objects.filter(email__iexact=login).annotate(confirmed=Count("identities", filter=confirmed))
    return users.order_by("-is_staff", "-confirmed", "date_joined").first()


class LoginOrEmailBackend(ModelBackend):
    """Saytga ham, admin panelga ham login yoki email bilan kiriladi."""

    def authenticate(self, request, username=None, password=None, **kwargs):
        if username is None or password is None:
            return None
        user = find_user(username)
        if user is None:
            # Hisob yo'qligi javob vaqtidan bilinmasligi uchun parol baribir hisoblanadi.
            User().set_password(password)
            return None
        return user if user.check_password(password) and self.user_can_authenticate(user) else None
