from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import IsAuthenticated
from rest_framework.viewsets import ModelViewSet

from .models import vehicules
from .serializers import VehiculeSerializer


class VehiculeViewSet(ModelViewSet):
    serializer_class = VehiculeSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = vehicules.objects.select_related("entreprise")
        if self.request.user.role == "admin":
            return queryset
        enterprise = getattr(self.request.user, "entreprise", None)
        if enterprise is None or enterprise.type_entreprise != "transporteur":
            return queryset.none()
        return queryset.filter(entreprise=enterprise)

    def perform_create(self, serializer):
        enterprise = getattr(self.request.user, "entreprise", None)
        if enterprise is None or enterprise.type_entreprise != "transporteur":
            raise PermissionDenied(
                "Un compte associé à une entreprise transporteur est requis."
            )
        serializer.save(entreprise=enterprise)
