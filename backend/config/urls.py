from django.conf import settings
from django.contrib import admin
from django.urls import include, path

from portfolio.views import media

admin.site.site_header = "shakhzodtojiev.uz"
admin.site.site_title = "shakhzodtojiev.uz"
admin.site.index_title = "Sayt mazmuni"

urlpatterns = [
    path(f"{settings.ADMIN_PATH}/", admin.site.urls),
    path("api/v1/", include("portfolio.urls")),
    path("api/v1/", include("accounts.urls")),
    path("api/v1/", include("comments.urls")),
    path("api/v1/", include("quizzes.urls")),
    path("api/v1/", include("courses.urls")),
    path("api/v1/", include("opensource.urls")),
    path("api/v1/", include("contribute.urls")),
    path("media/<str:name>", media, name="media"),
]
