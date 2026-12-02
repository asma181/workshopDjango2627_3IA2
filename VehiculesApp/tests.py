from rest_framework.test import APITestCase
from django.urls import reverse

from EntreprisesApp.models import Utilsateur, entreprise
from .models import vehicules


class VehiculeApiTests(APITestCase):
    def create_user(self, username, role="transporteur"):
        return Utilsateur.objects.create_user(
            username=username,
            email=f"{username}@gmail.com",
            telephone="12345678",
            role=role,
            password="Complex-pass-839!",
        )

    def create_enterprise(self, user, suffix):
        return entreprise.objects.create(
            raison_sociale=f"{user.username} Transport",
            matricule_fiscale=f"1234567/A/B/M/{suffix}",
            type_entreprise="transporteur",
            adresse="12 Rue de la République, Tunis",
            gerant=user,
        )

    def test_create_assigns_request_enterprise_and_prevents_cross_owner_updates(self):
        owner = self.create_user("vehicle_owner")
        owner_company = self.create_enterprise(owner, "101")
        other = self.create_user("vehicle_other")
        other_company = self.create_enterprise(other, "102")
        vehicle = vehicules.objects.create(
            immatriculation="API-OTHER",
            capacite_kg=5000,
            entreprise=other_company,
            type_vehicule="fourgon",
        )

        self.client.force_authenticate(user=owner)
        response = self.client.post(
            reverse("vehicule-list"),
            {
                "immatriculation": "API-OWN",
                "capacite_kg": 4000,
                "type_vehicule": "fourgon",
                "entreprise": other_company.pk,
            },
            format="json",
        )

        self.assertEqual(response.status_code, 201, response.data)
        self.assertEqual(
            vehicules.objects.get(pk=response.data["id"]).entreprise,
            owner_company,
        )
        response = self.client.patch(
            reverse("vehicule-detail", kwargs={"pk": vehicle.pk}),
            {"capacite_kg": 1000},
            format="json",
        )
        self.assertEqual(response.status_code, 404)

    def test_vehicle_api_requires_authentication_and_transporteur_type(self):
        shipper = Utilsateur.objects.create_user(
            username="vehicle_shipper",
            email="vehicle_shipper@gmail.com",
            telephone="12345678",
            role="chargeur",
            password="Complex-pass-839!",
        )
        entreprise.objects.create(
            raison_sociale="Shipper Company",
            matricule_fiscale="1234567/A/B/M/103",
            type_entreprise="chargeur",
            adresse="12 Rue de la République, Tunis",
            gerant=shipper,
        )
        data = {
            "immatriculation": "API-DENIED",
            "capacite_kg": 4000,
            "type_vehicule": "fourgon",
        }

        response = self.client.post(reverse("vehicule-list"), data, format="json")
        self.assertIn(response.status_code, (401, 403))

        self.client.force_authenticate(user=shipper)
        response = self.client.post(reverse("vehicule-list"), data, format="json")
        self.assertEqual(response.status_code, 403)
