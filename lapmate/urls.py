"""Connect site URLs to admin, account, and market pages."""

# `settings` and `static` serve uploaded photos while running local development.
from django.conf import settings
from django.conf.urls.static import static
# Admin exposes catalog records for editing.
from django.contrib import admin
# `path` adds a URL; `include` loads another URL list.
from django.urls import include, path
# Reuse Django's built-in account logout page.
from django.contrib.auth import views as auth_views
# This login view serves the form inside the shared modal.
from market.views import ModalLoginView

# Match browser addresses to Django's built-in pages or our market app pages.
urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/login/", ModalLoginView.as_view(), name="login"),
    path("accounts/password-reset/", auth_views.PasswordResetView.as_view(
        template_name="registration/password_reset_form.html",
        email_template_name="registration/password_reset_email.html",
        subject_template_name="registration/password_reset_subject.txt",
        success_url="/accounts/password-reset/done/",
    ), name="password_reset"),
    path("accounts/password-reset/done/", auth_views.PasswordResetDoneView.as_view(
        template_name="registration/password_reset_done.html",
    ), name="password_reset_done"),
    path("accounts/reset/<uidb64>/<token>/", auth_views.PasswordResetConfirmView.as_view(
        template_name="registration/password_reset_confirm.html",
        success_url="/accounts/reset/complete/",
    ), name="password_reset_confirm"),
    path("accounts/reset/complete/", auth_views.PasswordResetCompleteView.as_view(
        template_name="registration/password_reset_complete.html",
    ), name="password_reset_complete"),
    path("accounts/logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("accounts/", include("market.auth_urls")),
    path("", include("market.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
