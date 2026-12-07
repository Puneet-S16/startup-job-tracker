"""Issue #118: forgot password, reset it by email.

Django swaps in a test outbox (`mail.outbox`) while tests run, so no real email is ever sent."""

import re

from django.contrib.auth import get_user_model
from django.core import mail
from django.test import TestCase, override_settings
from django.urls import reverse

User = get_user_model()
PASSWORD = "s3cure-pass-123"
NEW_PASSWORD = "brand-new-pass-789"


class PasswordResetTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(email="member@example.com", password=PASSWORD)

    def request_reset(self, email, **extra):
        return self.client.post(reverse("password_reset"), {"email": email}, **extra)

    def reset_link(self, message):
        match = re.search(r"https?://\S+/reset/\S+/", message.body)
        self.assertIsNotNone(match, "the email has no reset link")
        return match.group(0)

    def test_login_page_links_to_forgot_password(self):
        response = self.client.get(reverse("login"))
        self.assertContains(response, f'href="{reverse("password_reset")}"')
        self.assertContains(response, "Forgot password?")

    def test_all_reset_pages_use_the_prospect_card(self):
        self.assertContains(self.client.get(reverse("password_reset")), 'class="auth-card"')
        self.assertContains(self.client.get(reverse("password_reset_done")), 'class="auth-card"')
        self.assertContains(self.client.get(reverse("password_reset_complete")), 'class="auth-card"')
        bad_link = self.client.get(reverse("password_reset_confirm", args=["MQ", "bad-token"]))
        self.assertContains(bad_link, 'class="auth-card"')
        self.assertContains(bad_link, "no longer valid")

    def test_full_flow_request_email_link_new_password_login(self):
        response = self.request_reset("Member@Example.com")  # any capitalisation works, like on the log in page
        self.assertRedirects(response, reverse("password_reset_done"))
        self.assertEqual(len(mail.outbox), 1)
        message = mail.outbox[0]
        self.assertEqual(message.to, ["member@example.com"])
        self.assertIn("Prospect", message.subject)
        self.assertNotIn("\n", message.subject)
        self.assertEqual(message.alternatives[0].mimetype, "text/html")  # styled version next to the plain text

        link = self.reset_link(message)
        self.assertTrue(link.startswith("http://testserver/reset/"))
        self.assertIn(link, message.alternatives[0].content)
        # Django swaps the token in the address for a session value, then shows the "choose a new password" form.
        page = self.client.get(link, follow=True)
        self.assertContains(page, 'class="auth-card"')
        self.assertContains(page, 'name="new_password1"')
        set_password_url = page.redirect_chain[-1][0]

        done = self.client.post(set_password_url, {"new_password1": NEW_PASSWORD, "new_password2": NEW_PASSWORD})
        self.assertRedirects(done, reverse("password_reset_complete"))
        self.assertContains(self.client.get(reverse("password_reset_complete")), f'href="{reverse("login")}"')

        # The old password no longer works; the new one does, on the real log in page.
        self.assertFalse(self.client.login(username="member@example.com", password=PASSWORD))
        response = self.client.post(reverse("login"), {"username": "member@example.com", "password": NEW_PASSWORD})
        self.assertRedirects(response, reverse("home"))

        # The link works only once.
        self.client.post(reverse("logout"))
        self.assertContains(self.client.get(link, follow=True), "no longer valid")

    def test_new_password_must_pass_the_password_rules(self):
        self.request_reset("member@example.com")
        page = self.client.get(self.reset_link(mail.outbox[0]), follow=True)
        response = self.client.post(page.redirect_chain[-1][0], {"new_password1": "123", "new_password2": "123"})
        self.assertEqual(response.status_code, 200)
        self.assertTrue(self.client.login(username="member@example.com", password=PASSWORD))

    def test_unknown_email_shows_the_same_page_and_sends_nothing(self):
        known = self.request_reset("member@example.com")
        mail.outbox.clear()
        unknown = self.request_reset("nobody@example.com")
        self.assertRedirects(unknown, reverse("password_reset_done"))
        self.assertEqual(len(mail.outbox), 0)
        self.assertEqual(known.url, unknown.url)
        self.assertEqual(self.client.get(known.url).content, self.client.get(unknown.url).content)

    def test_link_uses_https_when_the_site_is_https(self):
        # On Render the site is https; the link in the email must be too (and use the site's own address).
        self.request_reset("member@example.com", secure=True)
        self.assertTrue(self.reset_link(mail.outbox[0]).startswith("https://testserver/reset/"))

    @override_settings(DEFAULT_FROM_EMAIL="Prospect <hello@example.org>")
    def test_email_comes_from_the_configured_sender(self):
        self.request_reset("member@example.com")
        self.assertEqual(mail.outbox[0].from_email, "Prospect <hello@example.org>")


class EmailSettingsTests(TestCase):
    """Email settings come from environment variables. Settings are read when the site starts, so each test
    re-runs config/settings.py with pretend environment variables (and a pretend command line), then puts it back."""

    def load_settings(self, env, command="runserver"):
        import contextlib
        import importlib
        import io
        import os
        import sys
        from unittest import mock

        import config.settings as settings_module

        # Fake values only. DEBUG and EMAIL_HOST are always given, so a developer's own .env can't change the result.
        base = {"DEBUG": "false", "EMAIL_HOST": "", "SECRET_KEY": "fake-secret", "DATABASE_URL": "sqlite:///unused.sqlite3"}
        stderr = io.StringIO()
        try:
            with mock.patch.dict(os.environ, {**base, **env}), mock.patch.object(sys, "argv", ["manage.py", command]):
                with contextlib.redirect_stderr(stderr):
                    importlib.reload(settings_module)
                values = {name: getattr(settings_module, name) for name in dir(settings_module) if name.isupper()}
        finally:
            importlib.reload(settings_module)  # back to the real test settings
        return values, stderr.getvalue()

    def test_no_email_host_on_render_drops_emails_and_warns(self):
        # Production today: DEBUG off, no EMAIL_HOST. The reset link must NOT end up in the logs.
        values, stderr = self.load_settings({})
        self.assertEqual(values["EMAIL_BACKEND"], "django.core.mail.backends.dummy.EmailBackend")
        self.assertIn("EMAIL_HOST not set: password reset emails are NOT being sent", stderr)

    def test_no_email_host_locally_prints_emails_in_the_terminal(self):
        values, stderr = self.load_settings({"DEBUG": "true"})
        self.assertEqual(values["EMAIL_BACKEND"], "django.core.mail.backends.console.EmailBackend")
        self.assertEqual(stderr, "")

    def test_no_email_host_in_tests_stays_quiet(self):
        # (Django's test runner then swaps in its in-memory outbox.)
        values, stderr = self.load_settings({}, command="test")
        self.assertEqual(values["EMAIL_BACKEND"], "django.core.mail.backends.console.EmailBackend")
        self.assertEqual(stderr, "")

    def test_email_host_set_uses_smtp_with_the_environment_values(self):
        values, stderr = self.load_settings(
            {
                "EMAIL_HOST": "smtp.example.com",
                "EMAIL_PORT": "2587",
                "EMAIL_HOST_USER": "fake-user",
                "EMAIL_HOST_PASSWORD": "fake-password",
                "EMAIL_USE_TLS": "true",
                "DEFAULT_FROM_EMAIL": "Prospect <hello@example.org>",
            }
        )
        self.assertEqual(values["EMAIL_BACKEND"], "django.core.mail.backends.smtp.EmailBackend")
        self.assertEqual(values["EMAIL_HOST"], "smtp.example.com")
        self.assertEqual(values["EMAIL_PORT"], 2587)
        self.assertEqual(values["EMAIL_HOST_USER"], "fake-user")
        self.assertEqual(values["EMAIL_HOST_PASSWORD"], "fake-password")
        self.assertTrue(values["EMAIL_USE_TLS"])
        self.assertEqual(values["DEFAULT_FROM_EMAIL"], "Prospect <hello@example.org>")
        self.assertEqual(stderr, "")
