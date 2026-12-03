from django import forms

from .models import Complaint


class ComplaintForm(forms.ModelForm):
    class Meta:
        model = Complaint
        fields = ("title", "description", "victim_details", "suspect_details", "incident_date", "location")
        widgets = {
            "victim_details": forms.Textarea(attrs={"rows": 3}),
            "suspect_details": forms.Textarea(attrs={"rows": 3}),
            "incident_date": forms.DateTimeInput(
                attrs={"type": "datetime-local"},
                format="%Y-%m-%dT%H:%M",
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["incident_date"].input_formats = ["%Y-%m-%dT%H:%M"]


class ComplaintStatusForm(forms.ModelForm):
    class Meta:
        model = Complaint
        fields = ("status",)