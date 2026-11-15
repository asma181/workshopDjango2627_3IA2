from django import forms

from EntreprisesApp.models import entreprise
from VehiculesApp.models import vehicules
from ExpeditionsApp.models import Expedition
from .models import Offre


class OffreForm(forms.ModelForm):
    class Meta:
        model = Offre
        fields = ("expedition", "prix", "delai_jours", "vehicule")

    def __init__(self, *args, user=None, expedition=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["expedition"].queryset = Expedition.objects.filter(
            status="publiee"
        )
        if expedition:
            self.fields["expedition"].initial = expedition
            self.fields["expedition"].widget = forms.HiddenInput()
        if self.instance.pk:
            self.fields["expedition"].disabled = True
        self.fields["vehicule"].queryset = vehicules.objects.none()
        if user and user.is_authenticated:
            if user.role == "admin":
                self.fields["vehicule"].queryset = vehicules.objects.filter(
                    disponible=True
                )
                return
            company = entreprise.objects.filter(
                gerant=user, type_entreprise="transporteur"
            ).first()
            if company:
                self.fields["vehicule"].queryset = company.vehicules.filter(
                    disponible=True
                )
