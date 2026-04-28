from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('mailing', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='emaillog',
            name='html_body',
            field=models.TextField(blank=True, null=True),
        ),
    ]
