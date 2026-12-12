"""Connect market page addresses to their request handlers."""

# `path` maps a URL pattern to a view function.
from django.urls import path

# Each view prepares the data for one page or small JSON response.
from . import views


# Connect each page address to the function that prepares its page.
urlpatterns = [
    path("", views.home, name="home"),
    path("finder/", views.finder, name="finder"),
    path("laptops/", views.browse, name="browse"),
    path("laptops/suggest/", views.search_suggestions, name="search_suggestions"),
    path("laptops/compare-suggest/", views.compare_suggestions, name="compare_suggestions"),
    path("laptops/wishlist/", views.wishlist, name="wishlist"),
    path("laptops/<int:pk>/wishlist/", views.wishlist_toggle, name="wishlist_toggle"),
    path("laptops/<int:pk>/", views.detail, name="detail"),
    path("compare/", views.compare, name="compare"),
    path("used/", views.used, name="used"),
    path("used/<int:pk>/", views.used_listing_detail, name="used_listing_detail"),
    path("used/<int:pk>/deactivate/", views.deactivate_listing, name="deactivate_listing"),
    path("used/new/", views.new_listing, name="new_listing"),
    path("repair/", views.repair, name="repair"),
]
