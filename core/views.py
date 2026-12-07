import logging
import os

from django.db import connection
from django.db.models import Count, OuterRef, Q, Subquery
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_safe

from jobs.models import Company, Job
from jobs.views import saved_job_ids

logger = logging.getLogger(__name__)


HOME_JOB_COUNT = 6         # "Latest jobs": two rows of three cards on a laptop
TICKER_COMPANY_COUNT = 12  # "Hiring now": companies with the most open jobs


def home(request):
    """Home page (issue #74), the same for everyone: Golden Gate photo, search, "Hiring now" ticker, latest jobs.

    Public since #71: logged-out visitors see the jobs too; Save leads them to sign up."""
    open_jobs = Job.objects.open()
    # At most one card per company (issue #97): keep only each company's newest open job, then take the newest 6.
    # Job's default ordering is newest first. The subquery runs inside the same database query (no query per
    # company), and select_related loads each company in that query too. Works on SQLite and Postgres.
    company_newest_job = open_jobs.filter(company=OuterRef("company")).order_by(*Job._meta.ordering).values("pk")[:1]
    newest_jobs = open_jobs.filter(pk=Subquery(company_newest_job)).select_related("company")[:HOME_JOB_COUNT]
    hiring = (
        Company.objects.annotate(open_count=Count("jobs", filter=Q(jobs__is_open=True)))
        .filter(open_count__gt=0)
        .order_by("-open_count", "name")[:TICKER_COMPANY_COUNT]
    )
    return render(request, "core/home.html", {
        "newest_jobs": newest_jobs,
        "open_job_count": open_jobs.count(),
        "hiring": hiring,
        "role_chips": [(value, label) for value, label in Job.RoleType.choices if value != Job.RoleType.OTHER],
        "saved_job_ids": saved_job_ids(request.user),
    })


@never_cache
@require_safe
def health(request):
    """Public health check: which code version is running, and can we reach the database?

    Render sets RENDER_GIT_COMMIT (the full commit id) and RENDER_SERVICE_NAME on each deploy, so this
    shows whether staging and production run the same version. Returns 503 if the database is down.
    It reveals no secrets: only the short commit id, the service name, "ok"/"error", and `real_jobs`: how many
    open jobs came from the real job import (issues #34, #67), to check the import is working without logging in.
    """
    commit = (os.environ.get("RENDER_GIT_COMMIT") or "unknown")[:7]
    service = os.environ.get("RENDER_SERVICE_NAME") or "local"
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
        database = "ok"
        real_jobs = Job.objects.open().exclude(source=Job.Source.MANUAL).count()
    except Exception as error:  # any database problem: report it, never crash
        # Log only the kind of error: the message could contain connection details.
        logger.warning("Health check: database unreachable (%s)", type(error).__name__)
        database = "error"
        real_jobs = None
    healthy = database == "ok"
    return JsonResponse(
        {"status": "ok" if healthy else "error", "commit": commit, "service": service, "database": database,
         "real_jobs": real_jobs},
        status=200 if healthy else 503,
    )
