"""Describe the records stored in the laptop catalog."""

# Read the project's configured account model for user links.
from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
# Supply the database fields used by every model below.
from django.db import models

MAX_MEDIA_SIZE = 10 * 1024 * 1024
def validate_media_size(upload):
    """Reject a photo larger than 10 MB."""
    if upload.size > MAX_MEDIA_SIZE:
        raise ValidationError("Each photo must be 10 MB or smaller.")


# Database table for optional contact details linked to a Django user.
class UserProfile(models.Model):
    """Store optional account details that do not belong on the user itself."""
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile",
    )
    # blank=True lets a user leave their phone number empty.
    mobile_number = models.CharField(max_length=20, blank=True)

    def __str__(self):
        # This is the friendly name shown for a profile in Django admin.
        return f"Profile: {self.user.username}"


# One row in this table represents one laptop in the catalog.
class Laptop(models.Model):
    """Store the laptop specifications and flags shown in the catalog."""
    # Main identity and hardware details shown on laptop pages.
    name = models.CharField(max_length=180)
    brand = models.CharField(max_length=80)
    series = models.CharField(max_length=120, blank=True)
    product_model = models.CharField(max_length=120, blank=True)
    processor = models.CharField(max_length=180, blank=True)
    ram_gb = models.PositiveSmallIntegerField(null=True, blank=True)
    # Store DDR/LPDDR generation so cards can show complete memory specs.
    memory_type = models.CharField(max_length=60, default="Not listed")
    storage_gb = models.PositiveSmallIntegerField(null=True, blank=True)
    gpu = models.CharField(max_length=120, blank=True)
    screen_inches = models.DecimalField(max_digits=4, decimal_places=1, null=True, blank=True)
    image_url = models.URLField(max_length=500, blank=True)
    product_url = models.URLField(max_length=500, blank=True)
    price_source = models.CharField(max_length=120, blank=True)
    price_checked_date = models.DateField(null=True, blank=True)
    purpose = models.CharField(max_length=40, blank=True)
    source_row = models.PositiveSmallIntegerField(null=True, blank=True, unique=True)
    # Preserve the workbook's remaining columns for the expanded details view.
    dataset_specs = models.JSONField(default=dict, blank=True)



    # Price and optional rating are stored in Indian rupees and out of five.
    price_inr = models.PositiveIntegerField(null=True, blank=True)
    rating = models.DecimalField(
        max_digits=2, decimal_places=1, null=True, blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(5)],
    )

    # Category and description help visitors decide what the laptop suits.
    category = models.CharField(max_length=40, default="Everyday")
    description = models.TextField(blank=True)

    # These switches power the launch, popular and sample-data labels.
    is_new_launch = models.BooleanField(default=False)
    is_trending = models.BooleanField(default=False)
    is_demo = models.BooleanField(default=False, help_text="Demo values are illustrative, not verified retailer data.")
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        # Display the laptop's name instead of a generic object number.
        return self.name

    @property
    def operating_system(self):
        """Find an OS field or OS label embedded in the workbook's feature text."""
        for label, value in self.dataset_specs.items():
            if label.strip().casefold() in {"os", "operating system"} and value not in (None, ""):
                return str(value).strip()
        for label, value in self.dataset_specs.items():
            if label.strip().casefold() == "other feature" and value:
                for feature in str(value).split("|"):
                    key, separator, detail = feature.partition(":")
                    if separator and key.strip().casefold() in {"os", "operating system"}:
                        return detail.strip()
        return "Not listed"


class LaptopPhoto(models.Model):
    """Store one or more photos for a catalog laptop."""
    laptop = models.ForeignKey(Laptop, on_delete=models.CASCADE, related_name="photos")
    image = models.ImageField(upload_to="laptops/", validators=[validate_media_size])

    class Meta:
        ordering = ("id",)

    def __str__(self):
        return f"Photo for {self.laptop.name}"


# A seller's second-hand laptop advertisement.
class UsedListing(models.Model):
    """Store a seller's second-hand laptop listing."""
    # Link the listing to its seller's Django account.
    seller = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="used_listings")

    # Details shown to people browsing used laptops.
    title = models.CharField(max_length=180)
    details = models.TextField()
    condition = models.CharField(max_length=40)
    price_inr = models.PositiveIntegerField()
    city = models.CharField(max_length=80)
    contact = models.CharField(max_length=120)
    contact_publicly = models.BooleanField(default=False)

    # Track when the ad was made and whether it should still be displayed.
    created_at = models.DateTimeField(auto_now_add=True)
    active = models.BooleanField(default=False, help_text="Approve the listing before it appears publicly.")
    # Mark sample ads so the page never presents them as real seller offers.
    is_demo = models.BooleanField(default=False)

    def __str__(self):
        # Show the listing title in Django admin.
        return self.title


class UsedListingPhoto(models.Model):
    """Store photos uploaded by the seller for a second-hand listing."""
    listing = models.ForeignKey(UsedListing, on_delete=models.CASCADE, related_name="photos")
    image = models.ImageField(upload_to="used-laptops/", validators=[validate_media_size])

    class Meta:
        ordering = ("id",)

    def __str__(self):
        return f"Photo for {self.listing.title}"


class WishlistItem(models.Model):
    """Save one laptop to one signed-in user's wishlist."""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="wishlist_items")
    laptop = models.ForeignKey(Laptop, on_delete=models.CASCADE, related_name="wishlisted_by")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        # Newest saved laptop appears first; duplicate saves are prevented.
        ordering = ("-created_at",)
        constraints = [models.UniqueConstraint(fields=("user", "laptop"), name="one_wishlist_entry_per_laptop")]

    def __str__(self):
        return f"{self.user}: {self.laptop}"
