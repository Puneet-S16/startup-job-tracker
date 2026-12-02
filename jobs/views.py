from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, render

from tracker.models import SavedJob

from .models import Company, Job


def saved_job_ids(user):
    """Ids of the jobs this user saved (none for logged-out visitors), so their button says "Saved"."""
    if not user.is_authenticated:
        return set()
    return set(SavedJob.objects.filter(user=user).order_by().values_list("job_id", flat=True))


SEARCH_MAX_WORDS = 8  # a pasted paragraph shouldn't turn into dozens of database conditions


def picked(request, name, allowed):
    """The values chosen for a multi-pick filter (e.g. ?role=product&role=strategy), in menu order.

    Unknown values are dropped, so an old or mistyped link still shows jobs instead of an error."""
    chosen = set(request.GET.getlist(name))
    return [value for value in allowed if value in chosen]


def job_list(request):
    """All open jobs, newest first, narrowed by an optional keyword search and filters in the URL (#26, #76).

    - ?q=<words>: every word must appear in the job title, the company name or the location (any case).
    - ?role=…&role=…: role types; several can be picked, a job matches any of them. Same for ?stage=… (company stage).
    - ?location=<location>: one location from the dropdown.
    Search and filters combine (a job must match all of them) and live in the address, so a link can be shared.
    Public: logged-out visitors can browse too (#71).
    """
    jobs = Job.objects.open().select_related("company")  # open jobs only; one query for jobs and their companies
    locations = list(Job.objects.open().order_by("location").values_list("location", flat=True).distinct())

    q = " ".join(request.GET.get("q", "").split())[:100]
    roles = picked(request, "role", Job.RoleType.values)
    stages = picked(request, "stage", Company.Stage.values)
    location = request.GET.get("location", "")
    if location not in locations:
        location = ""

    for word in q.split()[:SEARCH_MAX_WORDS]:
        jobs = jobs.filter(
            Q(title__icontains=word) | Q(company__name__icontains=word) | Q(location__icontains=word)
        )
    if roles:
        jobs = jobs.filter(role_type__in=roles)
    if stages:
        jobs = jobs.filter(company__stage__in=stages)
    if location:
        jobs = jobs.filter(location=location)

    return render(request, "jobs/job_list.html", {
        "jobs": jobs,
        "role_choices": Job.RoleType.choices,
        "stage_choices": Company.Stage.choices,
        "locations": locations,
        "selected": {"q": q, "roles": roles, "stages": stages, "location": location},
        "filters_active": bool(q or roles or stages or location),
        # Which of these jobs I already saved, so their button says "Saved" instead of "Save" (issue #28).
        "saved_job_ids": saved_job_ids(request.user),
    })


def job_detail(request, pk):
    """Everything about one job. An unknown job id shows the normal "not found" page.

    Closed jobs (no longer on the company's careers page) still open, e.g. from a tracker, with a notice."""
    job = get_object_or_404(Job.objects.select_related("company"), pk=pk)
    company = job.company
    # The banner's "Description · Stage · Location" line (#77); parts the company doesn't have are left out.
    banner_meta = [part for part in (company.description, company.get_stage_display(), company.location) if part]
    return render(request, "jobs/job_detail.html", {
        "job": job,
        "banner_meta": banner_meta,
        "saved_job_ids": saved_job_ids(request.user),
    })


def company_list(request):
    """Every company, A to Z, with how many open jobs each has (counted in the same query)."""
    companies = Company.objects.annotate(job_count=Count("jobs", filter=Q(jobs__is_open=True))).order_by("name")
    return render(request, "jobs/company_list.html", {"companies": companies})


def company_detail(request, pk):
    """One company: what it does, its stage, and all its open jobs (newest first).
    An unknown company id shows the normal "not found" page."""
    company = get_object_or_404(Company, pk=pk)
    jobs = company.jobs.open()  # open jobs only; Job's default ordering is newest first
    return render(request, "jobs/company_detail.html", {
        "company": company,
        "jobs": jobs,
        "saved_job_ids": saved_job_ids(request.user),  # for each row's Save button (#78)
    })
