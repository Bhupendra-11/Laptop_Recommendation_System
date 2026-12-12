"""Tell Django how to identify this app."""

# AppConfig is Django's settings class for one installed app.
from django.apps import AppConfig


# Django reads this class to identify the market app.
class MarketConfig(AppConfig):
    """Set the default ID type and app name for the market app."""
    default_auto_field = "django.db.models.BigAutoField"
    name = "market"
