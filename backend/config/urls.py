from django.contrib import admin
from django.urls import include, path

admin.site.site_header = "shakhzodtojiev.uz"
admin.site.site_title = "shakhzodtojiev.uz"
admin.site.index_title = "Sayt mazmuni"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/v1/", include("portfolio.urls")),
]
