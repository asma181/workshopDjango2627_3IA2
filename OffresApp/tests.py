from datetime import date

from django.urls import reverse
from rest_framework.test import APITestCase

from EntreprisesApp.models import Utilsateur, entreprise
from ExpeditionsApp.models import Expedition
from VehiculesApp.models import vehicules
from .models import Offre


class OffreApiTests(APITestCase):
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

    def test_create_uses_connected_transporteur_and_owned_vehicle(self):
        carrier = self.create_user("api_carrier", "transporteur")
        company = self.create_enterprise(carrier, "transporteur", "301")
        vehicle = vehicules.objects.create(
            immatriculation="API-OFFER-VEHICLE",
            capacite_kg=5000,
            entreprise=company,
            type_vehicule="fourgon",
        )
        shipper = self.create_user("api_shipper", "chargeur")
        shipper_company = self.create_enterprise(shipper, "chargeur", "302")
        expedition = Expedition.objects.create(
            entreprise=shipper_company,
            ville_depart="Tunis",
            ville_arrivee="Sfax",
            poids_kg="100.00",
            date_souhaitee=date(2026, 12, 20),
        )

        self.client.force_authenticate(user=carrier)
        response = self.client.post(
            reverse("offre-list"),
            {
                "expedition": expedition.pk,
                "prix": "250.00",
                "delai_jours": 2,
                "vehicule": vehicle.pk,
                "transporteur": shipper.pk,
                "status": "acceptee",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 201, response.data)
        offer = Offre.objects.get(pk=response.data["id"])
        self.assertEqual(offer.transporteur, carrier)
        self.assertEqual(offer.status, "proposee")

    def test_chargeur_cannot_create_offers_and_other_transporteurs_cannot_edit(self):
        carrier = self.create_user("api_offer_owner", "transporteur")
        company = self.create_enterprise(carrier, "transporteur", "303")
        vehicle = vehicules.objects.create(
            immatriculation="API-OFFER-OWNER",
            capacite_kg=5000,
            entreprise=company,
            type_vehicule="fourgon",
        )
        shipper = self.create_user("api_offer_shipper", "chargeur")
        shipper_company = self.create_enterprise(shipper, "chargeur", "304")
        expedition = Expedition.objects.create(
            entreprise=shipper_company,
            ville_depart="Tunis",
            ville_arrivee="Sfax",
            poids_kg="100.00",
            date_souhaitee=date(2026, 12, 20),
        )
        offer = Offre.objects.create(
            expedition=expedition,
            prix="250.00",
            delai_jours=2,
            vehicule=vehicle,
            transporteur=carrier,
        )
        other_shipper = self.create_user("api_offer_other", "chargeur")
        self.create_enterprise(other_shipper, "chargeur", "305")

        self.client.force_authenticate(user=other_shipper)
        response = self.client.post(
            reverse("offre-list"),
            {
                "expedition": expedition.pk,
                "prix": "300.00",
                "delai_jours": 3,
                "vehicule": vehicle.pk,
            },
            format="json",
        )
        self.assertEqual(response.status_code, 403)

        other_carrier = self.create_user("api_offer_other_carrier", "transporteur")
        self.create_enterprise(other_carrier, "transporteur", "306")
        self.client.force_authenticate(user=other_carrier)
        response = self.client.patch(
            reverse("offre-detail", kwargs={"pk": offer.pk}),
            {"prix": "1.00"},
            format="json",
        )
        self.assertEqual(response.status_code, 404)
