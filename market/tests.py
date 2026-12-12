import warnings
from pathlib import Path
from unittest.mock import patch

import joblib
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import SimpleTestCase, TestCase
from django.urls import reverse
from sklearn.exceptions import InconsistentVersionWarning

from market.models import Laptop


class BundledPriceModelCompatibilityTests(SimpleTestCase):
    def test_bundled_price_model_matches_installed_scikit_learn(self):
        model_path = Path(settings.BASE_DIR) / "price_model.pkl"
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always", InconsistentVersionWarning)
            joblib.load(model_path)

        compatibility_warnings = [
            item for item in caught
            if issubclass(item.category, InconsistentVersionWarning)
        ]
        self.assertEqual(compatibility_warnings, [])


class LaptopDetailPageTests(TestCase):
    def test_displays_populated_specs_and_hides_empty_specs_without_accordion(self):
        laptop = Laptop.objects.create(
            name="Detail test laptop",
            brand="Test",
            dataset_specs={
                "Memory": "16 GB",
                "Empty spec": "",
                "Missing spec": None,
                "Zero": 0,
                "Disabled": False,
            },
        )

        response = self.client.get(reverse("detail", args=[laptop.pk]))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "<dt>Memory</dt><dd>16 GB</dd>", html=True)
        self.assertNotContains(response, "<dt>Series</dt>", html=True)
        self.assertNotContains(response, "<dt>Model</dt>", html=True)
        self.assertNotContains(response, "<dt>Purpose</dt>", html=True)
        self.assertNotContains(response, "<dt>Price source</dt>", html=True)
        self.assertNotContains(response, "<dt>Price checked</dt>", html=True)
        self.assertNotContains(response, "<dt>Description</dt>", html=True)
        self.assertNotContains(response, "<dt>Empty spec</dt>", html=True)
        self.assertNotContains(response, "<dt>Missing spec</dt>", html=True)
        self.assertContains(response, "<dt>Zero</dt><dd>0</dd>", html=True)
        self.assertContains(response, "<dt>Disabled</dt><dd>False</dd>", html=True)
        self.assertNotContains(response, "Show more laptop details")


class RepairGeminiIntegrationTests(TestCase):
    def test_problem_details_field_is_visible_for_every_category(self):
        response = self.client.get(reverse("repair"))

        self.assertContains(response, 'id="custom-issue"')
        self.assertNotContains(response, 'id="custom-issue-wrap" hidden')

    @patch("market.views.gemini_repair_steps", return_value=["Check the vents."])
    def test_preset_category_details_are_included_in_gemini_request(self, gemini_steps):
        response = self.client.post(
            reverse("repair"),
            {"issue": "overheat", "custom_issue": "Fan gets loud after five minutes."},
        )

        gemini_steps.assert_called_once_with(
            "The laptop gets very hot. User details: Fan gets loud after five minutes."
        )
        self.assertContains(response, "Gemini repair suggestions")
        self.assertContains(response, "Check the vents.")

    @patch("market.views.gemini_repair_steps", return_value=["Check the charger."])
    def test_preset_category_still_works_without_extra_details(self, gemini_steps):
        self.client.post(reverse("repair"), {"issue": "battery"})

        gemini_steps.assert_called_once_with("The battery runs out quickly")

    @patch("market.views.gemini_repair_steps", return_value=["Check the charger."])
    def test_problem_details_are_capped_at_500_characters(self, gemini_steps):
        self.client.post(
            reverse("repair"),
            {"issue": "battery", "custom_issue": "x" * 501},
        )

        gemini_steps.assert_called_once_with(
            f"The battery runs out quickly. User details: {'x' * 500}"
        )

    @patch("market.views.gemini_repair_steps")
    def test_other_category_requires_a_description(self, gemini_steps):
        response = self.client.post(
            reverse("repair"),
            {"issue": "other", "custom_issue": "   "},
        )

        self.assertContains(response, "Please describe the problem.")
        gemini_steps.assert_not_called()

    @patch("market.views.gemini_repair_steps", side_effect=RuntimeError("Gemini unavailable."))
    def test_gemini_failure_displays_safe_local_fallback(self, gemini_steps):
        response = self.client.post(reverse("repair"), {"issue": "battery"})

        self.assertContains(response, "Gemini unavailable.")
        self.assertContains(response, "Make the screen less bright.")

    @patch("market.views.gemini_repair_steps", return_value=["Check the charger."])
    def test_limits_gemini_repair_requests_per_client(self, gemini_steps):
        cache.clear()
        try:
            for _ in range(5):
                self.client.post(
                    reverse("repair"),
                    {"issue": "battery"},
                    REMOTE_ADDR="198.51.100.23",
                )

            response = self.client.post(
                reverse("repair"),
                {"issue": "battery"},
                REMOTE_ADDR="198.51.100.23",
            )

            self.assertContains(response, "Too many repair requests. Please wait a minute and try again.")
            self.assertContains(response, "Make the screen less bright.")
            self.assertEqual(gemini_steps.call_count, 5)
        finally:
            cache.clear()


class EmailLoginTests(TestCase):
    def test_username_matching_is_case_insensitive(self):
        get_user_model().objects.create_user(
            username="Lapmate",
            password="UpperPass123!",
        )
        user = get_user_model().objects.create_user(
            username="lapmate",
            password="CasePass123!",
        )

        response = self.client.post(
            reverse("login"),
            {"username": "LapMate", "password": "CasePass123!"},
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(int(self.client.session["_auth_user_id"]), user.pk)

    def test_registered_user_can_sign_in_with_email(self):
        user = get_user_model().objects.create_user(
            username="email-login-test",
            email="login@example.com",
            password="ValidPass123!",
        )

        response = self.client.post(
            reverse("login"),
            {"username": user.email, "password": "ValidPass123!"},
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(int(self.client.session["_auth_user_id"]), user.pk)

    def test_email_matching_is_case_sensitive_when_accounts_differ_only_by_email_case(self):
        get_user_model().objects.create_user(
            username="upper-email-account",
            email="Login@example.com",
            password="UpperPass123!",
        )
        lower_user = get_user_model().objects.create_user(
            username="lower-email-account",
            email="login@example.com",
            password="LowerPass123!",
        )

        response = self.client.post(
            reverse("login"),
            {"username": lower_user.email, "password": "LowerPass123!"},
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(int(self.client.session["_auth_user_id"]), lower_user.pk)
