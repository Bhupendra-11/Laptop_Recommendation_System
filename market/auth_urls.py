"""Connect account-creation URL to its form handler."""

# `path` registers the sign-up URL with Django.
from django.urls import path

# The sign-up handler validates the form and creates the account.
from .views import signup


# Account-related addresses, separate from the main laptop pages.
urlpatterns = [path("signup/", signup, name="signup")]
