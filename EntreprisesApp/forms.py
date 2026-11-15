from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import Utilsateur, entreprise


class UtilsateurCreationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = Utilsateur
        fields = (
            "username",
            "first_name",
            "last_name",
            "email",
            "telephone",
            "role",
        )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        role_choices = Utilsateur._meta.get_field("role").choices
        self.fields["role"].choices = [
            choice for choice in role_choices if choice[0] != "admin"
        ]
        self.fields["role"].initial = "chargeur"

class EntrepriseForm(forms.ModelForm):
    class Meta:
        model = entreprise
        fields = [
            'raison_sociale',
            'matricule_fiscale',
            'type_entreprise',
            'adresse',
            'gerant'
        ]

        widgets = {
            'raison_sociale': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nom de l entreprise'
            }),
            'matricule_fiscale': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Matricule fiscale'
            }),
            'type_entreprise': forms.Select(attrs={
                'class': 'form-control'
            }),
            'adresse': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Adresse de l entreprise'
            }),
            'gerant': forms.Select(attrs={
                'class': 'form-control'
            }),
        }