from django.urls import path

from . import views


urlpatterns = [
    path("submit/", views.submit_complaint, name="submit_complaint"),
    path("success/", views.complaint_success, name="complaint_success"),
    path("my/", views.my_complaints, name="my_complaints"),
    path(
        "my/<int:complaint_id>/",
        views.citizen_complaint_detail,
        name="citizen_complaint_detail",
    ),
    path("officer/", views.officer_complaints, name="officer_complaints"),
    path(
        "officer/<int:complaint_id>/",
        views.officer_complaint_detail,
        name="officer_complaint_detail",
    ),
    path(
        "officer/<int:complaint_id>/status/",
        views.update_complaint_status,
        name="update_complaint_status",
    ),
    path("admin-dashboard/", views.admin_dashboard, name="admin_dashboard"),
    path("admin-dashboard/assign/<int:complaint_id>/", views.assign_complaint, name="assign_complaint"),
    path("evidence/<int:evidence_id>/", views.download_evidence, name="download_evidence"),
]