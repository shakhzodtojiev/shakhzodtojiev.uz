from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('comments', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='comment',
            name='reviewed',
            field=models.BooleanField(db_default=False, default=False, help_text='Faqat admin uchun belgi: yangi izohlarni eskisidan ajratadi.', verbose_name="ko'rilgan"),
        ),
    ]
