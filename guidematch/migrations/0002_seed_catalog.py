"""Load the GuideMatch catalog after the schema exists."""

from django.db import migrations


def seed_catalog(apps, schema_editor):
    from guidematch.seed_data import seed_catalog as load_catalog

    load_catalog(apps=apps)


def unseed_catalog(apps, schema_editor):
    Booking = apps.get_model("guidematch", "Booking")
    Stop = apps.get_model("guidematch", "Stop")
    Tour = apps.get_model("guidematch", "Tour")
    Guide = apps.get_model("guidematch", "Guide")
    Region = apps.get_model("guidematch", "Region")
    Booking.objects.all().delete()
    Stop.objects.all().delete()
    Tour.objects.all().delete()
    Guide.objects.all().delete()
    Region.objects.all().delete()


class Migration(migrations.Migration):

    dependencies = [
        ("guidematch", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(seed_catalog, unseed_catalog),
    ]
