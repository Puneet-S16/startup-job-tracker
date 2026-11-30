from django.urls import path

from . import views

app_name = "tracker"

urlpatterns = [
    path("tracker/", views.tracker, name="list"),
    path("tracker/save/<int:job_id>/", views.save_job, name="save"),
    path("tracker/<int:pk>/status/", views.change_status, name="status"),
    path("tracker/<int:pk>/remove/", views.remove, name="remove"),
]
