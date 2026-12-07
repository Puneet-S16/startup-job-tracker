"""`python manage.py unlock_login someone@example.com`: let a locked-out person log in again right away (issue #120).

After 5 wrong passwords in 15 minutes the log in page pauses for that email (see accounts/login_limit.py).
This clears their failed attempts. `--all` clears everyone's. Safe to run any number of times.
"""

from django.core.management.base import BaseCommand, CommandError

from accounts.login_limit import unlock


class Command(BaseCommand):
    help = "Clear failed log-in attempts for one email (or --all), so a locked-out person can log in again."

    def add_arguments(self, parser):
        parser.add_argument("email", nargs="?", help="The email address that is locked out.")
        parser.add_argument("--all", action="store_true", help="Clear failed attempts for every email and address.")

    def handle(self, *args, **options):
        email = options["email"]
        if options["all"]:
            removed = unlock()
            self.stdout.write(self.style.SUCCESS(f"Cleared {removed} failed log-in attempts for everyone."))
        elif email:
            removed = unlock(email)
            self.stdout.write(self.style.SUCCESS(f"Cleared {removed} failed log-in attempts for {email.strip().lower()}."))
        else:
            raise CommandError("Give an email address, e.g. `python manage.py unlock_login someone@example.com`, or --all.")
