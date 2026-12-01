import logging
import os

from django.db import connection
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_safe

from jobs.models import Job

logger = logging.getLogger(__name__)


HOME_JOB_COUNT = 5


def home(request):
    """Home page: logged-in users see the newest jobs; logged-out visitors see an intro with Log in / Sign up."""
    newest_jobs = []
    if request.user.is_authenticated:
        # Job's default ordering is newest first; select_related loads each company in the same query.
        newest_jobs = Job.objects.open().select_related("company")[:HOME_JOB_COUNT]
    return render(request, "core/home.html", {"newest_jobs": newest_jobs})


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
