"""`python manage.py pick_brand_tints`: give companies a house colour picked from their logo (issue #73).

Only companies without a colour are changed, so colours the team typed in the admin are kept. `--all` re-picks every
company. A company whose logo can't be read is skipped with a warning (it shows the neutral grey) and is tried again
next time. Seed runs this after the job import.
"""

from django.core.management.base import BaseCommand

from jobs.models import Company
from jobs.tints import TintError, pick_tint


class Command(BaseCommand):
    help = "Pick each company's light house colour from its logo (only companies that don't have one)."

    def add_arguments(self, parser):
        parser.add_argument("--all", action="store_true", help="Re-pick every company, also ones that have a colour.")

    def handle(self, *args, **options):
        companies = Company.objects.order_by("name")
        if not options["all"]:
            companies = companies.filter(brand_tint="")
        picked = skipped = 0
        for company in companies:
            try:
                tint = pick_tint(company)
            except TintError as error:
                skipped += 1
                self.stdout.write(f"{company.name}: no house colour ({error}); it shows the neutral grey.")
                continue
            Company.objects.filter(pk=company.pk).update(brand_tint=tint)
            picked += 1
            self.stdout.write(f"{company.name}: {tint}")
        self.stdout.write(self.style.SUCCESS(f"House colours: {picked} picked, {skipped} without a usable logo."))
