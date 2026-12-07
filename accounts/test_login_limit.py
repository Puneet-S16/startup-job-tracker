"""Issue #120: limit wrong-password attempts at login, and send the HSTS header in production."""

import os
import subprocess
import sys
from datetime import timedelta
from io import StringIO
from unittest.mock import patch

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import RequestFactory, TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from accounts.login_limit import client_ip
from accounts.models import FailedLogin

User = get_user_model()
PASSWORD = "s3cure-pass-123"
LOCKED_TEXT = "Too many failed log-in attempts"


class LoginLimitTests(TestCase):
    def setUp(self):
        User.objects.create_user(email="member@example.com", password=PASSWORD)

    def login(self, password, email="member@example.com", **extra):
        return self.client.post(reverse("login"), {"username": email, "password": password}, **extra)

    def fail(self, times, email="member@example.com", **extra):
        for _ in range(times):
            response = self.login("wrong-password", email=email, **extra)
            self.assertEqual(response.status_code, 200)
            self.assertNotContains(response, LOCKED_TEXT)

    def assertLoggedIn(self, response):
        self.assertRedirects(response, reverse("home"))

    def test_sixth_attempt_is_refused_even_with_the_correct_password(self):
        self.fail(5)
        response = self.login(PASSWORD)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, LOCKED_TEXT)
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_four_failures_still_allow_the_correct_password(self):
        self.fail(4)
        self.assertLoggedIn(self.login(PASSWORD))

    def test_email_case_does_not_dodge_the_limit(self):
        for email in ["member@example.com", "MEMBER@example.com", "Member@Example.com", " member@example.com", "mEmber@example.COM"]:
            self.login("wrong-password", email=email)
        self.assertContains(self.login(PASSWORD), LOCKED_TEXT)

    def test_lockout_ends_after_the_window(self):
        self.fail(5)
        self.assertContains(self.login(PASSWORD), LOCKED_TEXT)
        # "Mock time": move every failure 16 minutes into the past.
        FailedLogin.objects.update(created_at=timezone.now() - timedelta(minutes=16))
        self.assertLoggedIn(self.login(PASSWORD))

    def test_success_resets_the_counter(self):
        self.fail(4)
        self.assertLoggedIn(self.login(PASSWORD))
        self.client.post(reverse("logout"))
        self.assertFalse(FailedLogin.objects.exists())
        # A fresh set of 4 typos is allowed again.
        self.fail(4)
        self.assertLoggedIn(self.login(PASSWORD))

    def test_lockout_is_per_email(self):
        User.objects.create_user(email="other@example.com", password=PASSWORD)
        self.fail(5, REMOTE_ADDR="10.0.0.1")
        response = self.login(PASSWORD, email="other@example.com", REMOTE_ADDR="10.0.0.2")
        self.assertLoggedIn(response)

    def test_success_on_another_account_does_not_reset_the_victims_count(self):
        # Regression (review of #120): an attacker guesses the victim's password 4 times, logs into their OWN account
        # from the same connection, then keeps guessing. The victim's count must survive that.
        User.objects.create_user(email="attacker@example.com", password=PASSWORD)
        self.fail(4, REMOTE_ADDR="10.0.0.5")
        self.assertLoggedIn(self.login(PASSWORD, email="attacker@example.com", REMOTE_ADDR="10.0.0.5"))
        self.client.post(reverse("logout"))
        self.fail(1, REMOTE_ADDR="10.0.0.5")  # 5th wrong guess in total
        self.assertContains(self.login("another-guess", REMOTE_ADDR="10.0.0.5"), LOCKED_TEXT)
        self.assertContains(self.login(PASSWORD, REMOTE_ADDR="10.0.0.5"), LOCKED_TEXT)

    def test_typos_from_several_people_on_one_network_do_not_lock_others_out(self):
        # Five people on the same Yale Wi-Fi each mistype once: a sixth person still logs in fine.
        for n in range(5):
            self.login("wrong-password", email=f"classmate{n}@example.com", REMOTE_ADDR="10.0.0.9")
        self.assertLoggedIn(self.login(PASSWORD, REMOTE_ADDR="10.0.0.9"))

    def test_lockout_by_ip_after_50_failures_across_many_emails(self):
        self.assertEqual(settings.LOGIN_FAILURE_IP_LIMIT, 50)
        # Add the failures straight to the table (50 real log in attempts would make the test slow).
        FailedLogin.objects.bulk_create(FailedLogin(email=f"guess{n}@example.com", ip="10.0.0.9") for n in range(49))
        self.assertLoggedIn(self.login(PASSWORD, REMOTE_ADDR="10.0.0.9"))  # 49: still allowed
        self.client.post(reverse("logout"))
        FailedLogin.objects.create(email="guess49@example.com", ip="10.0.0.9")
        self.assertContains(self.login(PASSWORD, REMOTE_ADDR="10.0.0.9"), LOCKED_TEXT)
        # Someone on another network is not affected.
        self.assertLoggedIn(self.login(PASSWORD, REMOTE_ADDR="10.0.0.10"))

    def test_counter_uses_the_accounts_stored_email(self):
        self.login("wrong-password", email="  MEMBER@Example.COM ")
        self.assertEqual(list(FailedLogin.objects.values_list("email", flat=True)), ["member@example.com"])

    def test_refused_attempts_do_not_extend_the_lockout(self):
        self.fail(5)
        for _ in range(3):
            self.login("wrong-password")
        self.assertEqual(FailedLogin.objects.count(), 5)

    def test_empty_form_is_not_counted(self):
        for _ in range(6):
            self.client.post(reverse("login"), {"username": "", "password": ""})
        self.assertFalse(FailedLogin.objects.exists())

    def test_unlock_login_command(self):
        self.fail(5)
        out = StringIO()
        call_command("unlock_login", "MEMBER@example.com", stdout=out)
        self.assertIn("member@example.com", out.getvalue())
        self.assertLoggedIn(self.login(PASSWORD))

    def test_unlock_login_command_all(self):
        self.fail(5)
        call_command("unlock_login", "--all", stdout=StringIO())
        self.assertFalse(FailedLogin.objects.exists())

    def test_admin_login_is_limited_too(self):
        User.objects.create_superuser(email="boss@example.com", password=PASSWORD)
        url = reverse("admin:login")
        for _ in range(5):
            self.client.post(url, {"username": "boss@example.com", "password": "wrong-password"})
        response = self.client.post(url, {"username": "boss@example.com", "password": PASSWORD})
        self.assertContains(response, LOCKED_TEXT)

    def test_admin_refusing_a_non_staff_user_is_not_counted_as_a_guess(self):
        # member@example.com typing the RIGHT password at /admin/ is refused (not staff), but that isn't a wrong guess.
        url = reverse("admin:login")
        for _ in range(6):
            response = self.client.post(url, {"username": "member@example.com", "password": PASSWORD})
            self.assertNotContains(response, LOCKED_TEXT)
        self.assertFalse(FailedLogin.objects.exists())
        self.assertLoggedIn(self.login(PASSWORD))


class GraderAccountsStillLogInTests(TestCase):
    @patch.dict(os.environ, {"GRADER_ADMIN_PASSWORD": "admin-test-pass-123", "GRADER_MEMBER_PASSWORD": "member-test-pass-456"})
    def test_grader_accounts_log_in_through_the_login_page(self):
        call_command("seed", stdout=StringIO(), stderr=StringIO())
        for email, password in [("admin@example.com", "admin-test-pass-123"), ("member@example.com", "member-test-pass-456")]:
            response = self.client.post(reverse("login"), {"username": email, "password": password})
            self.assertRedirects(response, reverse("home"))
            self.client.post(reverse("logout"))


class ClientIpTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    @override_settings(LOGIN_TRUST_X_FORWARDED_FOR=False)
    def test_uses_remote_addr_when_proxy_header_is_not_trusted(self):
        request = self.factory.post("/login/", REMOTE_ADDR="10.1.1.1", HTTP_X_FORWARDED_FOR="1.2.3.4")
        self.assertEqual(client_ip(request), "10.1.1.1")

    @override_settings(LOGIN_TRUST_X_FORWARDED_FOR=True)
    def test_uses_first_forwarded_address_behind_render(self):
        request = self.factory.post("/login/", REMOTE_ADDR="10.1.1.1", HTTP_X_FORWARDED_FOR="1.2.3.4, 10.9.9.9")
        self.assertEqual(client_ip(request), "1.2.3.4")

    @override_settings(LOGIN_TRUST_X_FORWARDED_FOR=True)
    def test_ignores_garbage_in_the_forwarded_header(self):
        request = self.factory.post("/login/", REMOTE_ADDR="10.1.1.1", HTTP_X_FORWARDED_FOR="not-an-ip")
        self.assertEqual(client_ip(request), "10.1.1.1")


class HstsSettingTests(TestCase):
    def production_setting(self, name, debug):
        """Load config/settings.py in a fresh Python, the way Render does (not as a test run)."""
        env = {**os.environ, "DEBUG": debug, "SECRET_KEY": "x" * 50, "DATABASE_URL": "sqlite:///unused.sqlite3"}
        code = f"import config.settings as s; print(getattr(s, {name!r}, 0))"
        result = subprocess.run(
            [sys.executable, "-c", code], cwd=settings.BASE_DIR, env=env, capture_output=True, text=True, check=True
        )
        return result.stdout.strip()

    def test_hsts_is_on_when_debug_is_off(self):
        self.assertEqual(self.production_setting("SECURE_HSTS_SECONDS", "false"), "3600")
        self.assertEqual(self.production_setting("SECURE_HSTS_INCLUDE_SUBDOMAINS", "false"), "False")
        self.assertEqual(self.production_setting("SECURE_HSTS_PRELOAD", "false"), "False")

    def test_hsts_is_off_locally_with_debug(self):
        self.assertEqual(self.production_setting("SECURE_HSTS_SECONDS", "true"), "0")
