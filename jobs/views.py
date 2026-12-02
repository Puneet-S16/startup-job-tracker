from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, render

from tracker.models import SavedJob

from .models import Company, Job


def saved_job_ids(user):
    """Ids of the jobs this user saved (none for logged-out visitors), so their button says "Saved"."""
    if not user.is_authenticated:
        return set()
    return set(SavedJob.objects.filter(user=user).order_by().values_list("job_id", flat=True))


def job_list(request):
    """All jobs in one list, newest first, narrowed by optional filters in the URL.

    Filters: ?role=<role type>&location=<location>&stage=<company stage>. They combine
    (a job must match every chosen filter). An unknown value is ignored, so an old or
    mistyped link still shows jobs instead of an error. Public: logged-out visitors can browse too (#71).
    """
    jobs = Job.objects.open().select_related("company")  # open jobs only; one query for jobs and their companies
    locations = list(Job.objects.open().order_by("location").values_list("location", flat=True).distinct())

    role = request.GET.get("role", "")
    if role not in Job.RoleType.values:
        role = ""
    location = request.GET.get("location", "")
    if location not in locations:
        location = ""
    stage = request.GET.get("stage", "")
    if stage not in Company.Stage.values:
        stage = ""

    if role:
        jobs = jobs.filter(role_type=role)
    if location:
        jobs = jobs.filter(location=location)
    if stage:
        jobs = jobs.filter(company__stage=stage)

    return render(request, "jobs/job_list.html", {
        "jobs": jobs,
        "role_choices": Job.RoleType.choices,
        "stage_choices": Company.Stage.choices,
        "locations": locations,
        "selected": {"role": role, "location": location, "stage": stage},
        "filters_active": bool(role or location or stage),
        # Which of these jobs I already saved, so their button says "Saved" instead of "Save" (issue #28).
        "saved_job_ids": saved_job_ids(request.user),
    })


def job_detail(request, pk):
    """Everything about one job. An unknown job id shows the normal "not found" page.

    Closed jobs (no longer on the company's careers page) still open, e.g. from a tracker, with a notice."""
    job = get_object_or_404(Job.objects.select_related("company"), pk=pk)
    return render(request, "jobs/job_detail.html", {"job": job})


def company_list(request):
    """Every company, A to Z, with how many open jobs each has (counted in the same query)."""
    companies = Company.objects.annotate(job_count=Count("jobs", filter=Q(jobs__is_open=True))).order_by("name")
    return render(request, "jobs/company_list.html", {"companies": companies})


def company_detail(request, pk):
    """One company: what it does, its stage, and all its open jobs (newest first).
    An unknown company id shows the normal "not found" page."""
    company = get_object_or_404(Company, pk=pk)
    jobs = company.jobs.open()  # open jobs only; Job's default ordering is newest first
    return render(request, "jobs/company_detail.html", {"company": company, "jobs": jobs})
