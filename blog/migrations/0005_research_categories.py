from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("blog", "0004_alter_post_author_microviewentry_optionsstudyentry"),
    ]

    operations = [
        migrations.AddField(
            model_name="post",
            name="category",
            field=models.CharField(
                choices=[
                    ("commodities", "Commodities"),
                    ("macroeconomics", "Macroeconomics"),
                    ("fixed-income", "Fixed Income"),
                    ("digital-assets", "Digital Assets"),
                    ("market-commentary", "Market Commentary"),
                ],
                default="market-commentary",
                max_length=32,
            ),
        ),
        migrations.AddField(
            model_name="microviewentry",
            name="category",
            field=models.CharField(
                choices=[
                    ("equities", "Equities"),
                ],
                default="equities",
                max_length=32,
            ),
        ),
    ]
