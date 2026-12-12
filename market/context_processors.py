"""Add the signed-in user's saved laptops to every rendered page."""

# WishlistItem is queried so shared header buttons show their saved state.
from .models import WishlistItem


def wishlist_context(request):
    """Give templates an empty wishlist for guests and saved IDs for members."""
    if not request.user.is_authenticated:
        return {"wishlist_laptop_ids": set(), "wishlist_count": 0}
    laptop_ids = set(WishlistItem.objects.filter(user=request.user).values_list("laptop_id", flat=True))
    return {"wishlist_laptop_ids": laptop_ids, "wishlist_count": len(laptop_ids)}
