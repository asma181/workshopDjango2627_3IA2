from datetime import date

from django.urls import reverse
from rest_framework.test import APITestCase

from EntreprisesApp.models import Utilsateur, entreprise
from .models import Expedition


class ExpeditionApiTests(APITestCase):
    def create_user(self, username, role):
        return Utilsateur.objects.create_user(
            username=username,
            email=f"{username}@gmail.com",
            telephone="12345678",
            role=role,
            password="Complex-pass-839!",
        )

    def create_enterprise(self, user, company_type, suffix):
        return entreprise.objects.create(
            raison_sociale=f"{user.username} Company",
            matricule_fiscale=f"1234567/A/B/M/{suffix}",
            type_entreprise=company_type,
            adresse="12 Rue de la République, Tunis",
            gerant=user,
        )

    def expedition_data(self, **overrides):
        return {
            "ville_depart": "Tunis",
            "ville_arrivee": "Sfax",
            "poids_kg": "125.50",
            "date_souhaitee": date(2026, 12, 15).isoformat(),
            "description": "Pièces détachées",
            **overrides,
        }

    def test_api_list_is_public_and_only_lists_published_expeditions(self):
        shipper = self.create_user("api_shipper", "chargeur")
        company = self.create_enterprise(shipper, "chargeur", "001")
        Expedition.objects.create(entreprise=company, **self.expedition_data())
        Expedition.objects.create(
            entreprise=company,
            status="attribuee",
            **self.expedition_data(ville_depart="Sousse"),
        )

        response = self.client.get(reverse("expedition-list"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)

    def test_api_create_assigns_own_enterprise_and_ignores_client_owned_fields(self):
        shipper = self.create_user("api_creator", "chargeur")
        company = self.create_enterprise(shipper, "chargeur", "002")
        other_shipper = self.create_user("other_api", "chargeur")
        other_company = self.create_enterprise(other_shipper, "chargeur", "003")
        self.client.force_authenticate(user=shipper)

        response = self.client.post(
            reverse("expedition-list"),
            self.expedition_data(
                entreprise=other_company.pk,
                status="livree",
                reference="EXP-99-99999",
            ),
            format="json",
        )

        self.assertEqual(response.status_code, 201, response.data)
        expedition = Expedition.objects.get(pk=response.data["id"])
        self.assertEqual(expedition.entreprise, company)
        self.assertEqual(expedition.status, "publiee")
        self.assertNotEqual(expedition.reference, "EXP-99-99999")

    def test_api_writes_require_chargeur_and_other_owners_get_404(self):
        carrier = self.create_user("api_carrier", "transporteur")
        self.create_enterprise(carrier, "transporteur", "004")
        shipper = self.create_user("api_owner", "chargeur")
        company = self.create_enterprise(shipper, "chargeur", "005")
        expedition = Expedition.objects.create(
            entreprise=company, **self.expedition_data()
        )

        self.client.force_authenticate(user=carrier)
        denied = self.client.post(
            reverse("expedition-list"), self.expedition_data(), format="json"
        )
        self.assertEqual(denied.status_code, 403)

        other_shipper = self.create_user("api_other_owner", "chargeur")
        self.create_enterprise(other_shipper, "chargeur", "006")
        self.client.force_authenticate(user=other_shipper)
        response = self.client.patch(
            reverse("expedition-detail", kwargs={"pk": expedition.pk}),
            {"description": "Unauthorized edit"},
            format="json",
        )
        self.assertEqual(response.status_code, 404)

    def test_token_endpoint_returns_token_and_authenticates_api_requests(self):
        user = self.create_user("token_user", "chargeur")

        token_response = self.client.post(
            reverse("api-token-auth"),
            {"username": user.username, "password": "Complex-pass-839!"},
            format="json",
        )

        self.assertEqual(token_response.status_code, 200)
        self.assertTrue(token_response.data["token"])

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Token {token_response.data['token']}"
        )
        response = self.client.get(reverse("vehicule-list"))
        self.assertEqual(response.status_code, 200)
