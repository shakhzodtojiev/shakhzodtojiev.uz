from django.contrib.auth.models import User
from django.db import transaction
from django.db.models.signals import post_delete, post_save, pre_save
from django.dispatch import receiver

from .models import Member, Session


@receiver(post_save, sender=User)
def add_profile(sender, instance, created, raw, **kwargs):
    """Terminalda yoki admin panelda ochilgan hisobga ham profil ochiladi. Admin profili yashirin boshlanadi."""
    if created and not raw:
        name = instance.get_full_name() or instance.username
        Member.objects.get_or_create(user=instance, defaults={"name": name[:60], "public": not instance.is_staff})


@receiver(post_save, sender=User)
def end_old_sessions(sender, instance, created, raw, **kwargs):
    """Parol o'zgarsa yoki hisob bloklansa, bu qayerda qilinganidan qat'i nazar, saytdagi kirishlar yopiladi."""
    if created or raw:
        return
    sessions = Session.objects.filter(user=instance)
    if instance.is_active:
        sessions = sessions.exclude(password_mark=instance.get_session_auth_hash())
    sessions.delete()


def drop(storage, name):
    """Eski rasm fayli diskda qolmaydi. Baza o'zgarishi bekor bo'lsa, fayl ham joyida qoladi."""
    if name:
        transaction.on_commit(lambda: storage.delete(name))


@receiver(pre_save, sender=Member)
def drop_replaced_avatar(sender, instance, **kwargs):
    old = Member.objects.filter(pk=instance.pk).values_list("avatar", flat=True).first()
    if old and old != instance.avatar.name:
        drop(instance.avatar.storage, old)


@receiver(post_delete, sender=Member)
def drop_avatar(sender, instance, **kwargs):
    drop(instance.avatar.storage, instance.avatar.name)
