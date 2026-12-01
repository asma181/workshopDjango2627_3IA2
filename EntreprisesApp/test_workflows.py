from datetime import date

from django.test import TestCase
from django.urls import reverse

from ExpeditionsApp.forms import ExpeditionForm
from ExpeditionsApp.models import Expedition
from OffresApp.models import Offre
from VehiculesApp.forms import vehiculeForm
from VehiculesApp.models import vehicules
from EntreprisesApp.models import Utilsateur, entreprise


class SiteWorkflowTests(TestCase):
    def create_user(self, username, role="chargeur"):
        return Utilsateur.objects.create_user(
            username=username,
            email=f"{username}@gmail.com",
            telephone="12345678",
            role=role,
            password="Complex-pass-839!",
        )

    def create_enterprise(self, user, company_type):
        return entreprise.objects.create(
            raison_sociale=f"{user.username} Transport",
            matricule_fiscale=f"1234567/A/B/M/{user.pk[-3:]}",
            type_entreprise=company_type,
            adresse="12 Rue de la République, Tunis",
            gerant=user,
        )

    def test_registration_login_and_persistent_session(self):
        response = self.client.post(
            reverse("inscription"),
            {
                "username": "rememberme",
                "email": "rememberme@gmail.com",
                "telephone": "12345678",
                "password1": "Complex-pass-839!",
                "password2": "Complex-pass-839!",
            },
        )

        self.assertRedirects(response, reverse("home"))
        self.assertEqual(response.cookies["sessionid"]["max-age"], 1209600)
        self.assertEqual(self.client.get(reverse("home")).wsgi_request.user.username, "rememberme")
        self.client.post(reverse("logout"))
        self.assertFalse(self.client.get(reverse("home")).wsgi_request.user.is_authenticated)
        login_response = self.client.post(
            reverse("login"),
            {"username": "rememberme", "password": "Complex-pass-839!"},
        )
        self.assertRedirects(login_response, reverse("home"))
        self.assertEqual(self.client.get(reverse("home")).wsgi_request.user.username, "rememberme")

    def test_public_pages_render_for_anonymous_visitors(self):
        for route_name in ("home", "login", "inscription", "expedition_list", "vehicule_list", "entreprise_list"):
            with self.subTest(route=route_name):
                self.assertEqual(self.client.get(reverse(route_name)).status_code, 200)

    def test_new_user_can_reach_enterprise_creation_and_role_tracks_type(self):
        user = self.create_user("newcarrier")
        self.client.force_login(user)

        response = self.client.get(reverse("home"))
        self.assertContains(response, reverse("entreprise_create"))
        response = self.client.post(
            reverse("entreprise_create"),
            {
                "raison_sociale": "New Carrier Company",
                "matricule_fiscale": "1234567/A/B/M/001",
                "type_entreprise": "transporteur",
                "adresse": "12 Rue de la République, Tunis",
            },
        )

        self.assertRedirects(response, reverse("expedition_list"))
        user.refresh_from_db()
        self.assertEqual(user.role, "transporteur")
        self.assertEqual(user.entreprise.type_entreprise, "transporteur")

    def test_vehicle_and_expedition_forms_assign_enterprise_server_side(self):
        carrier = self.create_user("carrier", "transporteur")
        carrier_company = self.create_enterprise(carrier, "transporteur")
        self.client.force_login(carrier)
        vehicle_response = self.client.post(
            reverse("vehicule_create"),
            {
                "immatriculation": "TN-123",
                "capacite_kg": 5000,
                "type_vehicule": "fourgon",
            },
        )
        self.assertRedirects(vehicle_response, reverse("vehicule_list"))
        vehicle = vehicules.objects.get(immatriculation="TN-123")
        self.assertEqual(vehicle.entreprise, carrier_company)
        self.assertNotIn("entreprise", vehiculeForm().fields)

        shipper = self.create_user("shipper")
        shipper_company = self.create_enterprise(shipper, "chargeur")
        self.client.force_login(shipper)
        expedition_response = self.client.post(
            reverse("expedition_create"),
            {
                "ville_depart": "Tunis",
                "ville_arrivee": "Sfax",
                "poids_kg": "125.50",
                "date_souhaitee": date(2026, 12, 15).isoformat(),
                "description": "Pièces détachées",
            },
        )
        self.assertRedirects(expedition_response, reverse("expedition_list"))
        expedition = Expedition.objects.get(entreprise=shipper_company)
        self.assertEqual(expedition.reference, "EXP-26-00001")
        self.assertEqual(expedition.status, "publiee")
        self.assertEqual(
            set(ExpeditionForm().fields),
            {"ville_depart", "ville_arrivee", "poids_kg", "date_souhaitee", "description"},
        )

    def test_transporteur_can_submit_offer_using_own_vehicle(self):
        carrier = self.create_user("offerer", "transporteur")
        company = self.create_enterprise(carrier, "transporteur")
        vehicle = vehicules.objects.create(
            immatriculation="TN-OFFER",
            capacite_kg=5000,
            entreprise=company,
            type_vehicule="fourgon",
        )
        shipper = self.create_user("offer_shipper")
        shipper_company = self.create_enterprise(shipper, "chargeur")
        expedition = Expedition.objects.create(
            entreprise=shipper_company,
            ville_depart="Tunis",
            ville_arrivee="Sfax",
            poids_kg="100.00",
            date_souhaitee=date(2026, 12, 20),
        )

        self.client.force_login(carrier)
        response = self.client.post(
            reverse("offre_create"),
            {
                "expedition": expedition.pk,
                "prix": "250.00",
                "delai_jours": 2,
                "vehicule": vehicle.pk,
            },
        )

        self.assertRedirects(
            response, reverse("expedition_detail", kwargs={"reference": expedition.pk})
        )
        offer = Offre.objects.get(expedition=expedition, transporteur=carrier)
        self.assertEqual(offer.vehicule, vehicle)

    def test_role_specific_forms_and_password_change_render_and_submit(self):
        carrier = self.create_user("form_carrier", "transporteur")
        self.create_enterprise(carrier, "transporteur")
        self.client.force_login(carrier)
        self.assertEqual(self.client.get(reverse("vehicule_create")).status_code, 200)
        self.assertEqual(self.client.get(reverse("offre_create")).status_code, 200)

        shipper = self.create_user("form_shipper")
        self.create_enterprise(shipper, "chargeur")
        self.client.force_login(shipper)
        self.assertEqual(self.client.get(reverse("expedition_create")).status_code, 200)
        self.assertEqual(self.client.get(reverse("password_change")).status_code, 200)
        response = self.client.post(
            reverse("password_change"),
            {
                "old_password": "Complex-pass-839!",
                "new_password1": "Another-Complex-Password-492!",
                "new_password2": "Another-Complex-Password-492!",
            },
        )
        self.assertRedirects(response, reverse("password_change_done"))
        shipper.refresh_from_db()
        self.assertTrue(shipper.check_password("Another-Complex-Password-492!"))

    def test_anonymous_redirects_and_other_company_objects_are_hidden(self):
        carrier_a = self.create_user("carrier_a", "transporteur")
        carrier_b = self.create_user("carrier_b", "transporteur")
        self.create_enterprise(carrier_a, "transporteur")
        vehicle = vehicules.objects.create(
            immatriculation="TN-OTHER",
            capacite_kg=4000,
            entreprise=self.create_enterprise(carrier_b, "transporteur"),
            type_vehicule="fourgon",
        )
        shipper_a = self.create_user("shipper_a")
        shipper_b = self.create_user("shipper_b")
        self.create_enterprise(shipper_a, "chargeur")
        expedition = Expedition.objects.create(
            entreprise=self.create_enterprise(shipper_b, "chargeur"),
            ville_depart="Tunis",
            ville_arrivee="Sousse",
            poids_kg="100.00",
            date_souhaitee=date(2026, 12, 20),
        )

        response = self.client.get(reverse("vehicule_create"))
        self.assertRedirects(
            response, f"{reverse('login')}?next={reverse('vehicule_create')}"
        )
        self.client.force_login(carrier_a)
        self.assertEqual(self.client.get(reverse("expedition_create")).status_code, 403)
        self.assertEqual(
            self.client.get(
                reverse("vehicule_update", kwargs={"pk": vehicle.pk})
            ).status_code,
            404,
        )

        self.client.force_login(shipper_a)
        self.assertEqual(self.client.get(reverse("vehicule_create")).status_code, 403)
        self.assertEqual(
            self.client.get(
                reverse("expedition_update", kwargs={"pk": expedition.pk})
            ).status_code,
            404,
        )
