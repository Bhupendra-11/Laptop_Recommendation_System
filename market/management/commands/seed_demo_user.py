"""Create a regular demo account for local sign-in checks."""

import os

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from market.models import UserProfile


class Command(BaseCommand):
    help = "Create a non-admin demo account if it does not already exist."

    def handle(self, *args, **options):
        user_model = get_user_model()
        username = os.environ.get("DEMO_USERNAME", "demo")
        password = os.environ.get("DEMO_PASSWORD", "LaptopDemo2026!")
        user, created = user_model.objects.get_or_create(
            username=username,
            defaults={
                "email": "demo@example.com",
                "first_name": "Demo",
                "is_staff": False,
                "is_superuser": False,
            },
        )
        if created:
            user.set_password(password)
            user.save(update_fields=["password"])
            UserProfile.objects.get_or_create(user=user)
            self.stdout.write(self.style.SUCCESS(f"Created demo account: {username}"))
        else:
            self.stdout.write(self.style.WARNING(
                f"Account '{username}' already exists; left it unchanged."
            ))
