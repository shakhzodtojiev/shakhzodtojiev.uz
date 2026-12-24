from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("accounts", "0002_profiles_for_existing_users"),
    ]

    operations = [
        migrations.AlterField(
            model_name="identity",
            name="provider",
            field=models.CharField(
                choices=[
                    ("google", "Google"),
                    ("telegram", "Telegram"),
                    ("github", "GitHub"),
                    ("email", "Email"),
                ],
                max_length=10,
                verbose_name="usul",
            ),
        ),
    ]
