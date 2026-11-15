from django import forms

from EntreprisesApp.models import entreprise
from .models import Expedition


class ExpeditionForm(forms.ModelForm):
    class Meta:
        model = Expedition
        fields = ("poids_kg", "entreprise")

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        companies = entreprise.objects.filter(type_entreprise="chargeur")
        if user and user.role != "admin":
            companies = companies.filter(gerant=user)
        self.fields["entreprise"].queryset = companies
