from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import Utilsateur, entreprise


class UtilsateurCreationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = Utilsateur
        fields = (
            "username",
            "email",
            "telephone",
        )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["email"].required = True
        self.fields["telephone"].required = True

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = "chargeur"
        if commit:
            user.save()
        return user

class EntrepriseForm(forms.ModelForm):
    class Meta:
        model = entreprise
        fields = [
            'raison_sociale',
            'matricule_fiscale',
            'type_entreprise',
            'adresse',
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
        }