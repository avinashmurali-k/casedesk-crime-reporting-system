from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from .models import Complaint


User = get_user_model()


class RoleAccessTests(TestCase):
    def setUp(self):
        self.citizen = User.objects.create_user(username="citizen_test", password="TestPass123!", role="CITIZEN")
        self.officer = User.objects.create_user(username="officer_test", password="TestPass123!", role="OFFICER")
        self.admin = User.objects.create_user(username="admin_test", password="TestPass123!", role="ADMIN")

    def test_citizen_home_access(self):
        self.client.login(username="citizen_test", password="TestPass123!")
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)

    def test_citizen_cannot_access_officer_list(self):
        self.client.login(username="citizen_test", password="TestPass123!")
        response = self.client.get(reverse("officer_complaints"))
        self.assertEqual(response.status_code, 403)

    def test_officer_cannot_access_admin_dashboard(self):
        self.client.login(username="officer_test", password="TestPass123!")
        response = self.client.get(reverse("admin_dashboard"))
        self.assertEqual(response.status_code, 403)

    def test_admin_dashboard_access(self):
        self.client.login(username="admin_test", password="TestPass123!")
        response = self.client.get(reverse("admin_dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Recent complaints")
        self.assertContains(response, "Reports by status")
