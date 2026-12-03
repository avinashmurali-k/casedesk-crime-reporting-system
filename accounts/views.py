from django.contrib.auth import login
from django.shortcuts import redirect, render

from .forms import CitizenRegistrationForm


def register(request):
    if request.user.is_authenticated:
        return redirect("home")

    if request.method == "POST":
        form = CitizenRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.role = "CITIZEN"
            user.save()
            login(request, user)
            return redirect("home")
    else:
        form = CitizenRegistrationForm()

    return render(request, "registration/register.html", {"form": form})