from rest_framework import serializers

from .models import vehicules


class VehiculeSerializer(serializers.ModelSerializer):
    class Meta:
        model = vehicules
        fields = "__all__"
        read_only_fields = ("entreprise", "created_at", "updated_at")
