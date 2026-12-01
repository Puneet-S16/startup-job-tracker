"""`python manage.py import_jobs`: pull open jobs from each company's careers page (issue #34).

For every company with a careers page on Greenhouse, Lever or Ashby (the `careers_url` field, set by hand in
the admin or by `import_companies` from a `careers_url` column), it reads the board's public job list and:

- creates jobs it hasn't seen before, and updates the ones it has (matched by the link to the posting, so
  running it twice creates no duplicates);
- marks jobs that are no longer on the board as **closed**, which hides them from /jobs/, the home page,
  company pages and "For you" (saved jobs stay in people's trackers, labelled "No longer listed");
- by default only imports roles that fit MBA students (product, strategy, operations, VC / investing and
  other business roles), skipping engineering, design and research. `--all-roles` imports everything.

Companies on other careers sites are skipped and listed. If one company's board can't be read, the others still
import, and that company's jobs are left as they were (never closed because of a network problem).

Options:
  --company "Ramp"   only this company (exact name)
  --all-roles        also import engineering, design and research roles
  --dry-run          show what would change without saving anything
"""

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from jobs.job_boards import JobBoardError, classify_role, fetch_jobs, parse_careers_url
from jobs.models import Company, Job


class DryRun(Exception):
    """Raised inside the transaction to undo a --dry-run."""


class Command(BaseCommand):
    help = "Import open jobs from companies' Greenhouse / Lever / Ashby careers pages."

    def add_arguments(self, parser):
        parser.add_argument("--company", help="Only import this company (exact name).")
        parser.add_argument("--all-roles", action="store_true", help="Also import engineering, design and research roles.")
        parser.add_argument("--dry-run", action="store_true", help="Show what would change without saving.")

    def handle(self, *args, **options):
        companies = Company.objects.exclude(careers_url="").order_by("name")
        if options["company"]:
            companies = companies.filter(name=options["company"])
            if not companies:
                raise CommandError(f"No company named {options['company']!r} with a careers page.")
        if not companies:
            self.stdout.write(self.style.WARNING("No companies have a careers page yet, so there is nothing to import."))
            return

        totals = {"created": 0, "updated": 0, "closed": 0, "skipped_roles": 0}
        problems = []
        for company in companies:
            board = parse_careers_url(company.careers_url)
            if board is None:
                problems.append(f"{company.name}: careers page {company.careers_url} is not on Greenhouse, Lever or Ashby, skipped.")
                continue
            provider, board_name = board
            try:
                postings = fetch_jobs(provider, board_name)
            except JobBoardError as error:
                problems.append(f"{company.name}: {error}. Its jobs were left unchanged.")
                continue

            try:
                with transaction.atomic():
                    counts = self.import_company(company, provider, postings, options["all_roles"])
                    if options["dry_run"]:
                        raise DryRun
            except DryRun:
                pass
            for key in totals:
                totals[key] += counts[key]
            self.stdout.write(
                f"{company.name} ({provider.label}): {counts['created']} new, {counts['updated']} updated, "
                f"{counts['unchanged']} unchanged, {counts['closed']} closed, "
                f"{counts['skipped_roles']} engineering/design/other roles skipped."
            )

        for line in problems:
            self.stdout.write(self.style.WARNING(line))
        prefix = "Dry run, nothing saved. Would have: " if options["dry_run"] else "Done: "
        self.stdout.write(self.style.SUCCESS(
            f"{prefix}{totals['created']} new, {totals['updated']} updated, {totals['closed']} closed; "
            f"{len(problems)} compan{'y' if len(problems) == 1 else 'ies'} with problems."
        ))

    def import_company(self, company, provider, postings, all_roles):
        now = timezone.now()
        counts = {"created": 0, "updated": 0, "unchanged": 0, "closed": 0, "skipped_roles": 0}
        existing = {job.apply_url: job for job in Job.objects.filter(company=company)}
        seen = set()

        for posting in postings:
            role_type = classify_role(posting.title, posting.department)
            if role_type is None:
                if not all_roles:
                    counts["skipped_roles"] += 1
                    continue
                role_type = Job.RoleType.OTHER
            if posting.apply_url in seen:
                continue  # the same posting listed twice on one board
            seen.add(posting.apply_url)

            job = existing.get(posting.apply_url)
            fields = {
                "title": posting.title,
                "location": posting.location,
                "role_type": role_type,
                "posted_date": posting.posted_date,
                "source": provider,
                "is_open": True,
            }
            if job is None:
                Job.objects.create(company=company, apply_url=posting.apply_url, last_seen_at=now, **fields)
                counts["created"] += 1
                continue
            changed = any(getattr(job, name) != value for name, value in fields.items())
            for name, value in fields.items():
                setattr(job, name, value)
            job.last_seen_at = now
            job.save()
            counts["updated" if changed else "unchanged"] += 1

        # Jobs this board gave us before but no longer lists (or that no longer pass the role filter) are closed.
        # Jobs added by hand or by the demo seed (source "") are never touched.
        counts["closed"] = (
            Job.objects.filter(company=company, source=provider, is_open=True)
            .exclude(apply_url__in=seen)
            .update(is_open=False)
        )
        return counts
