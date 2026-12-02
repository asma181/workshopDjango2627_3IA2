from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers

from ExpeditionsApp.models import Expedition
from VehiculesApp.models import vehicules
from .models import Offre


class OffreSerializer(serializers.ModelSerializer):
    class Meta:
        model = Offre
        fields = "__all__"
        read_only_fields = (
            "transporteur",
            "status",
            "date_proposition",
            "created_at",
            "updated_at",
        )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        request = self.context.get("request")
        user = getattr(request, "user", None)
        enterprise = getattr(user, "entreprise", None)
        self.fields["expedition"].queryset = Expedition.objects.filter(
            status="publiee"
        )
        if getattr(user, "role", None) == "admin":
            self.fields["vehicule"].queryset = vehicules.objects.all()
        else:
            self.fields["vehicule"].queryset = (
                vehicules.objects.filter(entreprise=enterprise, disponible=True)
                if enterprise is not None
                else vehicules.objects.none()
            )

    def create(self, validated_data):
        try:
            return super().create(validated_data)
        except DjangoValidationError as error:
            raise serializers.ValidationError(
                getattr(error, "message_dict", {"detail": error.messages})
            ) from error

    def update(self, instance, validated_data):
        try:
            return super().update(instance, validated_data)
        except DjangoValidationError as error:
            raise serializers.ValidationError(
                getattr(error, "message_dict", {"detail": error.messages})
            ) from error
