from django.contrib.auth.models import User
from django.db.models.signals import pre_delete
from django.dispatch import receiver


@receiver(pre_delete, sender=User)
def remove_comments(sender, instance, **kwargs):
    """Odam o'z hisobini o'chirsa ham, admin o'chirsa ham, yozganlari saytda qolmaydi."""
    # Shu payt yozilayotgan izoh kutadi va hisob o'chgach yozilmaydi.
    User.objects.select_for_update().filter(pk=instance.pk).first()
    for comment in instance.comments.all():
        comment.remove()
