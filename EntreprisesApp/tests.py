from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APITestCase

from EntreprisesApp.models import Utilsateur
from EntreprisesApp.models import entreprise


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


class EntrepriseApiTests(APITestCase):
    def create_user(self, username):
        return Utilsateur.objects.create_user(
            username=username,
            email=f"{username}@gmail.com",
            telephone="12345678",
            password="Complex-pass-839!",
        )

    def test_public_read_and_authenticated_create_assigns_owner(self):
        user = self.create_user("api_enterprise_owner")
        self.client.force_authenticate(user=user)
        response = self.client.post(
            reverse("entreprise-list"),
            {
                "raison_sociale": "API Company",
                "matricule_fiscale": "1234567/A/B/M/201",
                "type_entreprise": "transporteur",
                "adresse": "12 Rue de la République, Tunis",
                "gerant": "another-user",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 201, response.data)
        company = entreprise.objects.get(pk=response.data["id"])
        self.assertEqual(company.gerant, user)
        user.refresh_from_db()
        self.assertEqual(user.role, "transporteur")

    def test_anonymous_list_is_public_and_only_owner_can_update_company(self):
        owner = self.create_user("api_company_a")
        other = self.create_user("api_company_b")
        company = entreprise.objects.create(
            raison_sociale="Public Company",
            matricule_fiscale="1234567/A/B/M/202",
            type_entreprise="chargeur",
            adresse="12 Rue de la République, Tunis",
            gerant=owner,
        )

        response = self.client.get(reverse("entreprise-list"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)

        self.client.force_authenticate(user=other)
        response = self.client.patch(
            reverse("entreprise-detail", kwargs={"pk": company.pk}),
            {"raison_sociale": "Unauthorized"},
            format="json",
        )
        self.assertEqual(response.status_code, 404)
