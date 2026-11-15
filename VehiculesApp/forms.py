from django import forms
from .models import vehicules
from EntreprisesApp.models import entreprise

class vehiculeForm(forms.ModelForm):
    class Meta:
        model = vehicules
        fields = ['capacite_kg', 'immatriculation', 'type_vehicule', 'entreprise']

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        companies = entreprise.objects.filter(type_entreprise='transporteur')
        if user and user.role != 'admin':
            companies = companies.filter(gerant=user)
        self.fields['entreprise'].queryset = companies