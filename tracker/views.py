from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from jobs.models import Job

from .models import SavedJob


def back_to(request, default):
    """Where to go after a button press: the page the form came from, if it's on our own site."""
    target = request.POST.get("next", "")
    if url_has_allowed_host_and_scheme(target, allowed_hosts={request.get_host()}, require_https=request.is_secure()):
        return redirect(target)
    return redirect(default)


@login_required
def tracker(request):
    """My saved jobs, most recently saved first. Only ever the logged-in user's own."""
    saved_jobs = SavedJob.objects.filter(user=request.user).select_related("job__company")
    return render(request, "tracker/list.html", {
        "saved_jobs": saved_jobs,
        "status_choices": SavedJob.Status.choices,
    })


@login_required
@require_POST
def save_job(request, job_id):
    """Save a job to my tracker. Saving it again changes nothing (no duplicates)."""
    job = get_object_or_404(Job, pk=job_id)
    _, created = SavedJob.objects.get_or_create(user=request.user, job=job)
    if created:
        messages.success(request, f"Saved “{job.title}” to your tracker.")
    return back_to(request, "jobs:list")


@login_required
@require_POST
def change_status(request, pk):
    """Change the status of one of MY saved jobs. Someone else's saved job is "not found"."""
    saved = get_object_or_404(SavedJob, pk=pk, user=request.user)
    status = request.POST.get("status", "")
    if status in SavedJob.Status.values:
        saved.status = status
        saved.save(update_fields=["status", "updated_at"])
        messages.success(request, f"“{saved.job.title}” is now {saved.get_status_display()}.")
    else:
        messages.error(request, "Please pick one of the listed statuses.")
    return redirect("tracker:list")


@login_required
@require_POST
def remove(request, pk):
    """Remove one of MY saved jobs from the tracker. Someone else's saved job is "not found"."""
    saved = get_object_or_404(SavedJob, pk=pk, user=request.user)
    title = saved.job.title
    saved.delete()
    messages.success(request, f"Removed “{title}” from your tracker.")
    return redirect("tracker:list")
