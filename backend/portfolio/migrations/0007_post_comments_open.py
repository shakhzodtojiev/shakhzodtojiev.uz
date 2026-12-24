from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('portfolio', '0006_alter_profile_options'),
    ]

    operations = [
        migrations.AddField(
            model_name='post',
            name='comments_open',
            field=models.BooleanField(db_default=True, default=True, help_text='Belgi olinsa, yozilgan izohlar qoladi, yangisi qabul qilinmaydi. Yangiliklarga izoh yozilmaydi.', verbose_name='izoh yozish ochiq'),
        ),
    ]
