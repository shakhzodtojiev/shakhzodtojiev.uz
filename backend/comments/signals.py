from django.contrib.auth.models import User
from django.db.models.signals import pre_delete
from django.dispatch import receiver


@receiver(pre_delete, sender=User)
def remove_comments(sender, instance, **kwargs):
    """Whether the member or an admin deletes the account, nothing they wrote stays on the site."""
    # A comment being written at this moment waits, and isn't saved once the account is gone.
    User.objects.select_for_update().filter(pk=instance.pk).first()
    for comment in instance.comments.all():
        comment.remove()
