"""Add clearly marked sample listings to preview the used-laptop page."""

# Get the configured account model to attach demo listings to a seller.
from django.contrib.auth import get_user_model
# BaseCommand makes this file available as a `manage.py` command.
from django.core.management.base import BaseCommand

# UsedListing is the database table the demo command fills.
from market.models import UsedListing


# These prices and specs are illustrative; the sample ads are not for sale.
DEMO_LISTINGS = [
    {
        "title": "Lenovo IdeaPad Slim 3 (Demo)",
        "details": "Sample listing only. Ryzen 5, 8 GB RAM and 512 GB SSD. Not an offer for sale.",
        "condition": "Good",
        "price_inr": 28000,
    },
    {
        "title": "HP Pavilion 15 (Demo)",
        "details": "Sample listing only. Core i5, 16 GB RAM and 512 GB SSD. Not an offer for sale.",
        "condition": "Like new",
        "price_inr": 34500,
    },
    {
        "title": "ASUS Vivobook 14 OLED (Demo)",
        "details": "Sample listing only. Core i5, 16 GB RAM and 512 GB SSD. Not an offer for sale.",
        "condition": "Good",
        "price_inr": 45000,
    },
    {
        "title": "Dell Inspiron 15 (Demo)",
        "details": "Sample listing only. Ryzen 5, 8 GB RAM and 512 GB SSD. Not an offer for sale.",
        "condition": "Fair",
        "price_inr": 24500,
    },
]


class Command(BaseCommand):
    """Create the sample seller and add or refresh four sample ads."""

    help = "Seed four clearly marked, non-contactable used-laptop sample ads."

    def handle(self, *args, **options):
        # A dedicated account owns samples; it cannot be used to sign in.
        user_model = get_user_model()
        seller, created = user_model.objects.get_or_create(
            username="demo_used_seller",
            defaults={"email": ""},
        )
        if created:
            seller.set_unusable_password()
            seller.save(update_fields=["password"])

        # Reuse titles as stable keys so rerunning this command adds no duplicates.
        for listing in DEMO_LISTINGS:
            UsedListing.objects.update_or_create(
                title=listing["title"],
                defaults={
                    **listing,
                    "seller": seller,
                    "city": "Sample listing",
                    "contact": "Unavailable — demo only",
                    "active": True,
                    "is_demo": True,
                },
            )

        self.stdout.write(
            self.style.SUCCESS("Four clearly marked demo used-laptop listings are ready.")
        )
