from rest_framework import serializers

from .models import entreprise


class EntrepriseSerializer(serializers.ModelSerializer):
    class Meta:
        model = entreprise
        fields = (
            "id",
            "raison_sociale",
            "matricule_fiscale",
            "type_entreprise",
            "adresse",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("created_at", "updated_at")
