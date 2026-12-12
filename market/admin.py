"""Choose which catalog details appear in Django's admin screens."""

# Register and customize database records in Django's admin site.
from django.contrib import admin

# These are the database records managed by this app.
from .models import (
    Laptop,
    LaptopPhoto,
    UsedListing,
    UsedListingPhoto,
    UserProfile,
    WishlistItem,
)


class LaptopPhotoInline(admin.TabularInline):
    """Let staff attach several photos to each catalog laptop."""
    model = LaptopPhoto
    extra = 1


class UsedListingPhotoInline(admin.TabularInline):
    """Let staff review the photos attached to a used-laptop listing."""
    model = UsedListingPhoto
    extra = 0


# Customize how laptop rows can be searched and filtered in Django admin.
@admin.register(Laptop)
class LaptopAdmin(admin.ModelAdmin):
    """Show useful laptop columns and filters for catalog editors."""
    list_display = (
        "name",
        "brand",
        "price_inr",
        "category",
        "is_demo",
        "is_new_launch",
        "is_trending",
    )
    list_filter = ("is_demo", "brand", "category", "is_new_launch", "is_trending")
    search_fields = ("name", "brand", "processor")
    inlines = [LaptopPhotoInline]


@admin.register(UsedListing)
class UsedListingAdmin(admin.ModelAdmin):
    """Let staff review, approve, and search seller listings."""
    list_display = ("title", "seller", "price_inr", "city", "active", "is_demo", "created_at")
    list_filter = ("active", "is_demo", "condition", "city")
    search_fields = ("title", "seller__username", "city")
    list_editable = ("active",)
    inlines = [UsedListingPhotoInline]

# Keep account phone details and saved laptops manageable in admin too.
@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    """Show the account email instead of a separate phone field in profile admin."""
    fields = ("user", "user_email")
    readonly_fields = ("user_email",)
    list_display = ("user", "user_email")
    search_fields = ("user__username", "user__email")

    @admin.display(description="Email")
    def user_email(self, profile):
        return profile.user.email or "Not set"

admin.site.register(WishlistItem)
