from django.test import TestCase
from django.urls import reverse

from EntreprisesApp.models import Utilsateur


class SignUpViewTests(TestCase):
    def setUp(self):
        self.signup_url = reverse("register")
        self.valid_data = {
            "username": "newshipper",
            "first_name": "New",
            "last_name": "Shipper",
            "email": "newshipper@gmail.com",
            "telephone": "12345678",
            "password1": "N0tCommon-Long-Pass!839",
            "password2": "N0tCommon-Long-Pass!839",
        }

    def test_signup_creates_user_and_hashes_password(self):
        response = self.client.post(self.signup_url, self.valid_data)

        self.assertRedirects(response, reverse("home"))
        user = Utilsateur.objects.get(username="newshipper")
        self.assertEqual(user.role, "chargeur")
        self.assertTrue(user.check_password(self.valid_data["password1"]))
        self.assertTrue("_auth_user_id" in self.client.session)

    def test_signup_does_not_allow_admin_role(self):
        self.valid_data["role"] = "admin"

        response = self.client.post(self.signup_url, self.valid_data)

        self.assertRedirects(response, reverse("home"))
        user = Utilsateur.objects.get(username="newshipper")
        self.assertNotEqual(user.role, "admin")
        self.assertEqual(user.role, "chargeur")
