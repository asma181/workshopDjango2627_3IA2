from django import forms
from .models import vehicules
class vehiculeForm(forms.ModelForm):
    class Meta:
        model = vehicules
        fields = ['capacite_kg', 'immatriculation', 'type_vehicule', 'disponible']