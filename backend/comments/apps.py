from django.apps import AppConfig


class CommentsConfig(AppConfig):
    name = "comments"
    verbose_name = "Izohlar"

    def ready(self):
        from . import signals  # noqa: F401
