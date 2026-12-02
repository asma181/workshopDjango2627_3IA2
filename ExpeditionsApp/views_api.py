from rest_framework import viewsets
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import SAFE_METHODS, IsAuthenticated
from config.permissions import IsChargeur, IsOwnerEntrepriseOrAdmin
from .serializers import ExpeditionSerializer
from .models import Expedition


class ExpeditionViewSet(viewsets.ModelViewSet):
    serializer_class = ExpeditionSerializer

    def get_permissions(self):
        if self.action == "create":
            return [IsAuthenticated(), IsChargeur()]

        if self.action in ["update", "partial_update", "destroy"]:
            return [IsAuthenticated(), IsOwnerEntrepriseOrAdmin()]

        return [IsAuthenticated()]


    def get_queryset(self):
        return Expedition.objects.select_related("entreprise")

    def perform_create(self, serializer):
        enterprise = getattr(self.request.user, "entreprise", None)
        if enterprise is None or enterprise.type_entreprise != "chargeur":
            raise PermissionDenied(
                "Un compte associé à une entreprise chargeur est requis."
            )
        serializer.save(entreprise=enterprise)

