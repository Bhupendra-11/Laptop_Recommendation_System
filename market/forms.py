"""Collect and validate account details before creating a user."""

# Django forms create HTML inputs and check the submitted values.
from django import forms
# Use the user model configured by settings, so alternate user models also work.
from django.contrib.auth import get_user_model
# Reuse Django's username and password checks for account creation.
from django.contrib.auth.forms import UserCreationForm
# Check that phone numbers contain only familiar punctuation and digits.
from django.core.validators import RegexValidator
# Save the user and profile together so a partial account is not left behind.
from django.db import transaction

# The profile stores the optional phone number alongside the user account.
from .models import UserProfile

# Use the user model configured by this Django project.
User = get_user_model()

# Adds full name, email and optional phone fields to Django's sign-up form.
class SignupForm(UserCreationForm):
    """Add a person's name, email, and optional mobile number to sign-up."""
    full_name = forms.CharField(max_length=150, label="Full name")
    email = forms.EmailField(max_length=254)
    # Allow common phone-number characters; the method below checks digit count.
    mobile_number = forms.CharField(
        max_length=20,
        required=False,
        label="Mobile number (optional)",
        validators=[RegexValidator(r"^[0-9+() -]*$", "Enter a valid mobile number.")],
    )

    # Tell Django which account model and fields this form saves.
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("full_name", "username", "email", "mobile_number")

    def __init__(self, *args, **kwargs):
        """Keep the form fields in a friendly order."""
        super().__init__(*args, **kwargs)
        # Show our fields first, then Django's two password fields.
        self.order_fields(("full_name", "username", "email", "mobile_number", "password1", "password2"))

    def clean_email(self):
        """Reject duplicate email addresses, ignoring letter case."""
        # Ignore letter case so the same email cannot be registered twice.
        email = self.cleaned_data["email"].strip()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email

    def clean_mobile_number(self):
        """Allow an empty number, otherwise require 7 to 15 digits."""
        # Allow common phone punctuation, but require 7 to 15 actual digits.
        mobile = self.cleaned_data.get("mobile_number", "").strip()
        digits = sum(character.isdigit() for character in mobile)
        if mobile and not 7 <= digits <= 15:
            raise forms.ValidationError("Enter a mobile number with 7 to 15 digits.")
        return mobile

    @transaction.atomic
    def save(self, commit=True):
        """Save the account and its optional phone profile together."""
        # Save the account and its profile together so they cannot get out of sync.
        user = super().save(commit=False)
        names = self.cleaned_data["full_name"].strip().split()
        user.first_name = names[0]
        user.last_name = " ".join(names[1:])
        user.email = self.cleaned_data["email"]
        if commit:
            user.save()
            UserProfile.objects.create(
                user=user,
                mobile_number=self.cleaned_data.get("mobile_number", ""),
            )
            self.save_m2m()
        return user
