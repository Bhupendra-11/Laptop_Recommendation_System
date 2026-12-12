from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ("market", "0011_dataset_catalog_fields"),
    ]

    operations = [
        migrations.DeleteModel(name="LaptopVideo"),
        migrations.DeleteModel(name="UsedListingVideo"),
    ]
