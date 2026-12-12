from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ("market", "0007_remove_retailoffer_laptop_delete_listingreport_and_more"),
    ]

    operations = [
        migrations.CreateModel(
            name="LaptopPhoto",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("image", models.ImageField(upload_to="laptops/")),
                ("laptop", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="photos", to="market.laptop")),
            ],
            options={"ordering": ("id",)},
        ),
        migrations.CreateModel(
            name="UsedListingPhoto",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("image", models.ImageField(upload_to="used-laptops/")),
                ("listing", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="photos", to="market.usedlisting")),
            ],
            options={"ordering": ("id",)},
        ),
    ]
