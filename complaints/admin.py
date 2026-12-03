from django.contrib import admin

from .models import Complaint, ComplaintStatusHistory, Evidence


class ComplaintStatusHistoryInline(admin.TabularInline):
    model = ComplaintStatusHistory
    extra = 0
    can_delete = False
    fields = (
        "previous_status",
        "new_status",
        "changed_by",
        "note",
        "created_at",
    )
    readonly_fields = fields
    ordering = ("-created_at",)

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(Complaint)
class ComplaintAdmin(admin.ModelAdmin):
    list_display = (
        "reference_code",
        "title",
        "citizen",
        "status",
        "assigned_officer",
        "incident_date",
        "created_at",
    )
    list_editable = ("assigned_officer",)
    list_filter = ("status", "assigned_officer", "incident_date", "created_at")
    search_fields = (
        "title",
        "description",
        "citizen__username",
        "assigned_officer__username",
    )
    readonly_fields = ("reference_code", "created_at", "updated_at")
    inlines = (ComplaintStatusHistoryInline,)

    def get_search_results(self, request, queryset, search_term):
        queryset, use_distinct = super().get_search_results(
            request,
            queryset,
            search_term,
        )

        reference_digits = search_term.strip().upper()
        if reference_digits.startswith("CR-"):
            reference_digits = reference_digits[3:]

        if reference_digits.isdigit() and len(reference_digits) <= 18:
            queryset |= self.model.objects.filter(pk=int(reference_digits))

        return queryset, use_distinct


@admin.register(ComplaintStatusHistory)
class ComplaintStatusHistoryAdmin(admin.ModelAdmin):
    list_display = (
        "complaint",
        "previous_status",
        "new_status",
        "changed_by",
        "created_at",
    )
    list_filter = ("new_status", "created_at")
    search_fields = (
        "complaint__title",
        "changed_by__username",
        "note",
    )
    readonly_fields = (
        "complaint",
        "previous_status",
        "new_status",
        "changed_by",
        "note",
        "created_at",
    )
    ordering = ("-created_at",)

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

@admin.register(Evidence)
class EvidenceAdmin(admin.ModelAdmin):
    list_display = ("complaint", "description", "uploaded_by", "uploaded_at")
    list_filter = ("uploaded_at",)
    search_fields = ("complaint__title", "description")
    readonly_fields = ("uploaded_at",)
