from django.db import migrations


def add_profiles(apps, schema_editor):
    """Oldin ochilgan hisoblarga (admin) profil ochadi. Admin profili yashirin boshlanadi."""
    User, Member = apps.get_model("auth", "User"), apps.get_model("accounts", "Member")
    for user in User.objects.filter(member=None):
        Member.objects.create(user=user, name=user.username[:60], public=not user.is_staff)


class Migration(migrations.Migration):
    dependencies = [("accounts", "0001_initial"), ("auth", "0012_alter_user_first_name_max_length")]
    operations = [migrations.RunPython(add_profiles, migrations.RunPython.noop)]
