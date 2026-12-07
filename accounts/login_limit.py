"""Slow down password guessing at the log in page (issue #120).

Plain-language summary: after 5 wrong passwords for one email (or 50 from one internet address) within 15 minutes,
the log in page refuses further attempts, even with the right password, until those 15 minutes have passed.
A successful log in clears that email's count. The per-address limit is much higher than the per-email one because
many people can share one address (Yale Wi-Fi, a classroom of graders), and the address can be faked (see client_ip). Each wrong attempt is a row in the FailedLogin table, so all web server
processes share the same count. Refused attempts are not recorded, so the wait never gets longer than 15 minutes.

To unlock someone early: `python manage.py unlock_login their@email.com`, or delete their rows in the Django
admin under "Failed logins" (see README, "Locked out of logging in").
"""

import ipaddress
from datetime import timedelta

from django.conf import settings
from django.contrib.auth import get_user_model
from django.utils import timezone

from .models import FailedLogin

LOCKED_MESSAGE = (
    "Too many failed log-in attempts. For your security, log in is paused for this account or connection. "
    "Please wait 15 minutes and try again."
)


def window_start():
    return timezone.now() - timedelta(minutes=settings.LOGIN_FAILURE_WINDOW_MINUTES)


def normalise_email(value):
    """Emails are case-insensitive here (see UserManager), so 'Member@Example.com' counts as 'member@example.com'."""
    return (value or "").strip().lower()[:254]


def client_ip(request):
    """The visitor's internet address, or None if we can't tell.

    On Render the app sits behind Render's proxy, so REMOTE_ADDR is the proxy's own address, the same for every
    visitor. Counting by it would lock everybody out together. Render passes the real visitor address in the
    X-Forwarded-For header, so when LOGIN_TRUST_X_FORWARDED_FOR is on (automatically on Render, off locally) we
    take its FIRST entry. A visitor can put a fake value there, so the per-address limit is only a speed bump;
    the per-email limit is the real protection and can't be dodged by faking headers. Anything that isn't a valid
    IP address is ignored, and we fall back to REMOTE_ADDR.
    """
    if request is None:
        return None
    candidates = []
    if settings.LOGIN_TRUST_X_FORWARDED_FOR:
        candidates.append(request.META.get("HTTP_X_FORWARDED_FOR", "").split(",")[0])
    candidates.append(request.META.get("REMOTE_ADDR", ""))
    for candidate in candidates:
        try:
            return str(ipaddress.ip_address(candidate.strip()))
        except ValueError:
            continue
    return None


def counter_key(typed_email):
    """The email the failure count is kept under.

    If the typed email belongs to an account (found with the same case-insensitive lookup the log in uses), use that
    account's stored email, so case or lookalike variants of one account can't get a separate, fresh count.
    Otherwise use the typed email, lower-cased.
    """
    email = normalise_email(typed_email)
    if not email:
        return ""
    user = get_user_model().objects.filter(email__iexact=email).first()
    return user.email if user else email


def is_locked(email, ip):
    """Locked if this email has 5 recent failures, or this address has 50 (see settings)."""
    recent = FailedLogin.objects.filter(created_at__gte=window_start())
    if email and recent.filter(email=email).count() >= settings.LOGIN_FAILURE_LIMIT:
        return True
    return bool(ip) and recent.filter(ip=ip).count() >= settings.LOGIN_FAILURE_IP_LIMIT


def record_failure(email, ip):
    FailedLogin.objects.filter(created_at__lt=window_start()).delete()  # tidy up rows nobody counts any more
    FailedLogin.objects.create(email=email, ip=ip)


def reset(email):
    """After a successful log in: clear the count for THIS email only.

    The address's count is deliberately left alone: otherwise someone could guess another person's password a few
    times, log into their own account from the same connection to wipe the count, and repeat forever. Clearing only
    the email that just logged in means another account's count can't be reset without that account's password.
    """
    if email:
        FailedLogin.objects.filter(email=email).delete()


def unlock(email=None):
    """Remove the failed attempts for one email (or for everyone when email is None). Returns how many were removed."""
    rows = FailedLogin.objects.all() if email is None else FailedLogin.objects.filter(email=counter_key(email))
    return rows.delete()[0]
