import os

from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db import models, transaction
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ComplaintForm
from .models import Complaint, ComplaintStatusHistory, Evidence


@login_required
def submit_complaint(request):
    if request.user.role != "CITIZEN":
        raise PermissionDenied("Only citizens can submit complaints.")

    if request.method == "POST":
        form = ComplaintForm(request.POST, request.FILES)
        if form.is_valid():
            uploaded_files = request.FILES.getlist("evidence")
            error = None
            for uploaded in uploaded_files:
                if uploaded.size > 5 * 1024 * 1024:
                    error = "Each evidence file must be 5 MB or smaller."
                    break
                if not uploaded.name.lower().endswith((".jpg", ".jpeg", ".png", ".pdf")):
                    error = "Evidence must be JPG, PNG, or PDF files."
                    break
            if error:
                form.add_error(None, error)
            else:
                with transaction.atomic():
                    complaint = form.save(commit=False)
                    complaint.citizen = request.user
                    complaint.save()
                    ComplaintStatusHistory.objects.create(
                        complaint=complaint,
                        previous_status="",
                        new_status=complaint.status,
                        changed_by=request.user,
                        note="Complaint submitted.",
                    )
                    for uploaded in uploaded_files:
                        Evidence.objects.create(
                            complaint=complaint,
                            file=uploaded,
                            uploaded_by=request.user,
                        )
                request.session["last_submitted_complaint_id"] = complaint.pk
                return redirect("complaint_success")
    else:
        form = ComplaintForm()

    return render(request, "complaints/complaint_form.html", {"form": form})


@login_required
def complaint_success(request):
    if request.user.role != "CITIZEN":
        raise PermissionDenied("Only citizens can view this page.")

    complaint_id = request.session.pop("last_submitted_complaint_id", None)
    complaint = None

    if complaint_id:
        complaint = Complaint.objects.filter(
            pk=complaint_id,
            citizen=request.user,
        ).first()

    return render(
        request,
        "complaints/complaint_success.html",
        {"complaint": complaint},
    )


@login_required
def my_complaints(request):
    if request.user.role != "CITIZEN":
        raise PermissionDenied("Only citizens can view their complaints.")

    complaints = Complaint.objects.filter(
        citizen=request.user
    ).order_by("-created_at")

    return render(
        request,
        "complaints/my_complaints.html",
        {"complaints": complaints},
    )


@login_required
def citizen_complaint_detail(request, complaint_id):
    if request.user.role != "CITIZEN":
        raise PermissionDenied("Only citizens can view complaint details.")

    complaint = get_object_or_404(
        Complaint,
        pk=complaint_id,
        citizen=request.user,
    )

    return render(
        request,
        "complaints/citizen_complaint_detail.html",
        {"complaint": complaint},
    )


@login_required
def officer_complaints(request):
    if request.user.role != "OFFICER":
        raise PermissionDenied("Only officers can view this page.")

    complaint_list = Complaint.objects.filter(assigned_officer=request.user)

    status_filter = request.GET.get("status", "")
    search_query = request.GET.get("q", "").strip()

    if status_filter:
        complaint_list = complaint_list.filter(status=status_filter)

    if search_query:
        search_filter = (
            models.Q(title__icontains=search_query)
            | models.Q(description__icontains=search_query)
            | models.Q(location__icontains=search_query)
            | models.Q(citizen__username__icontains=search_query)
        )

        reference_digits = search_query.upper()
        if reference_digits.startswith("CR-"):
            reference_digits = reference_digits[3:]

        if reference_digits.isdigit() and len(reference_digits) <= 18:
            search_filter |= models.Q(pk=int(reference_digits))

        complaint_list = complaint_list.filter(search_filter)

    complaint_list = complaint_list.order_by("-created_at")
    page_obj = Paginator(complaint_list, 10).get_page(request.GET.get("page"))

    return render(
        request,
        "complaints/officer_complaints.html",
        {
            "complaints": page_obj,
            "page_obj": page_obj,
            "status_choices": Complaint.Status.choices,
            "status_filter": status_filter,
            "search_query": search_query,
        },
    )


@login_required
def officer_complaint_detail(request, complaint_id):
    if request.user.role != "OFFICER":
        raise PermissionDenied("Only officers can view complaint details.")

    complaint = get_object_or_404(
        Complaint,
        pk=complaint_id,
        assigned_officer=request.user,
    )

    return render(
        request,
        "complaints/officer_complaint_detail.html",
        {"complaint": complaint},
    )


@login_required
def update_complaint_status(request, complaint_id):
    if request.user.role != "OFFICER":
        raise PermissionDenied("Only officers can update complaint statuses.")

    if request.method != "POST":
        raise PermissionDenied("Status updates must use POST.")

    complaint = get_object_or_404(
        Complaint,
        pk=complaint_id,
        assigned_officer=request.user,
    )

    new_status = request.POST.get("status", "")
    valid_statuses = {value for value, label in Complaint.Status.choices}

    if new_status not in valid_statuses:
        messages.error(request, "Please select a valid status.")
        return redirect("officer_complaint_detail", complaint_id=complaint.id)

    previous_status = complaint.status
    note = request.POST.get("note", "").strip()

    if new_status == previous_status:
        messages.info(request, "The complaint already has that status.")
        return redirect("officer_complaint_detail", complaint_id=complaint.id)

    with transaction.atomic():
        complaint.status = new_status
        complaint.save(update_fields=["status", "updated_at"])

        ComplaintStatusHistory.objects.create(
            complaint=complaint,
            previous_status=previous_status,
            new_status=new_status,
            changed_by=request.user,
            note=note,
        )

    messages.success(request, "Status updated and history saved.")
    return redirect("officer_complaint_detail", complaint_id=complaint.id)


@login_required
def admin_dashboard(request):
    if request.user.role != "ADMIN":
        raise PermissionDenied("Only admins can view this page.")

    status_counts = []
    for value, label in Complaint.Status.choices:
        status_counts.append({
            "label": label,
            "count": Complaint.objects.filter(status=value).count(),
        })

    total_complaints = Complaint.objects.count()
    assigned_complaints = Complaint.objects.filter(
        assigned_officer__isnull=False
    ).count()
    unassigned_complaints = Complaint.objects.filter(
        assigned_officer__isnull=True
    ).count()

    User = get_user_model()
    officers = User.objects.filter(role="OFFICER").order_by("username")
    unassigned_list = (
        Complaint.objects.filter(assigned_officer__isnull=True)
        .select_related("citizen")
        .order_by("-created_at")
    )
    officer_workloads = (
        User.objects.filter(role="OFFICER")
        .annotate(complaint_count=Count("assigned_complaints"))
        .order_by("username")
    )
    recent_complaints = (
        Complaint.objects.select_related("citizen", "assigned_officer")
        .order_by("-created_at")[:8]
    )

    return render(
        request,
        "complaints/admin_dashboard.html",
        {
            "status_counts": status_counts,
            "total_complaints": total_complaints,
            "assigned_complaints": assigned_complaints,
            "unassigned_complaints": unassigned_complaints,
            "officer_workloads": officer_workloads,
            "officers": officers,
            "unassigned_list": unassigned_list,
            "recent_complaints": recent_complaints,
        },
    )


@login_required
def download_evidence(request, evidence_id):
    evidence = get_object_or_404(Evidence.objects.select_related("complaint"), pk=evidence_id)
    complaint = evidence.complaint
    allowed = (
        request.user.role == "ADMIN"
        or complaint.citizen_id == request.user.id
        or complaint.assigned_officer_id == request.user.id
    )
    if not allowed:
        raise PermissionDenied("You are not allowed to access this evidence.")
    from django.http import FileResponse
    return FileResponse(evidence.file.open("rb"), as_attachment=True, filename=os.path.basename(evidence.file.name))


@login_required
def assign_complaint(request, complaint_id):
    if request.user.role != "ADMIN":
        raise PermissionDenied("Only admins can assign complaints.")
    if request.method != "POST":
        raise PermissionDenied("Assignments must use POST.")
    complaint = get_object_or_404(Complaint, pk=complaint_id)
    officer_id = request.POST.get("officer", "")
    User = get_user_model()
    officer = User.objects.filter(pk=officer_id, role="OFFICER").first() if officer_id else None
    if officer_id and officer is None:
        messages.error(request, "Please choose a valid officer.")
    else:
        complaint.assigned_officer = officer
        complaint.save(update_fields=["assigned_officer", "updated_at"])
        messages.success(request, f"{complaint.reference_code} assignment updated.")
    return redirect("admin_dashboard")


@login_required
def home(request):
    role_names = {
        "CITIZEN": "Citizen",
        "OFFICER": "Officer",
        "ADMIN": "Admin",
    }
    role_name = role_names.get(request.user.role)

    if role_name is None:
        raise PermissionDenied("Your account does not have a recognized role.")

    return render(
        request,
        "complaints/home.html",
        {"role_name": role_name},
    )
