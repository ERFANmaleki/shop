from django.urls import reverse
from rest_framework.test import APITestCase

from .models import User


class AuthenticationApiTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            phone_number="+989121234567",
            password="SaferPassword1!",
            first_name="Ava",
            last_name="Customer",
        )

    def test_register_login_and_logout_blacklists_refresh_token(self):
        registration = self.client.post(
            reverse("register"),
            {
                "phone_number": "+989121234568",
                "first_name": "New",
                "last_name": "Customer",
                "password": "AnotherSafePass1!",
            },
            format="json",
        )
        self.assertEqual(registration.status_code, 201)
        self.assertNotIn("password", registration.data)

        login = self.client.post(
            reverse("login"),
            {
                "phone_number": self.user.phone_number,
                "password": "SaferPassword1!",
            },
            format="json",
        )
        self.assertEqual(login.status_code, 200)
        self.assertIn("access", login.data)
        refresh_token = login.data["refresh"]

        self.client.force_authenticate(user=self.user)
        logout = self.client.post(
            reverse("logout"),
            {"refresh": refresh_token},
            format="json",
        )
        self.assertEqual(logout.status_code, 204)

        refresh = self.client.post(
            reverse("token-refresh"),
            {"refresh": refresh_token},
            format="json",
        )
        self.assertEqual(refresh.status_code, 401)

    def test_profile_update_and_password_change(self):
        self.client.force_authenticate(user=self.user)
        profile = self.client.patch(
            reverse("profile"),
            {"first_name": "Updated"},
            format="json",
        )
        self.assertEqual(profile.status_code, 200)
        self.assertEqual(profile.data["first_name"], "Updated")

        response = self.client.post(
            reverse("change-password"),
            {
                "current_password": "SaferPassword1!",
                "new_password": "ChangedPassword2!",
            },
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password("ChangedPassword2!"))
