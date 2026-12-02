from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import BasePermission, IsAuthenticated
from rest_framework.viewsets import ModelViewSet

from .models import Offre
from .serializers import OffreSerializer


class OffreApiPermission(BasePermission):
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        if view.action in {"create", "update", "partial_update", "destroy"}:
            enterprise = getattr(request.user, "entreprise", None)
            return request.user.role == "admin" or (
                enterprise is not None
                and enterprise.type_entreprise == "transporteur"
            )
        return True


class OffreViewSet(ModelViewSet):
    serializer_class = OffreSerializer
    permission_classes = [IsAuthenticated, OffreApiPermission]

    def get_queryset(self):
        queryset = Offre.objects.select_related(
            "expedition__entreprise", "transporteur__entreprise", "vehicule"
        )
        user = self.request.user
        if user.role == "admin":
            return queryset
        if user.role == "transporteur":
            return queryset.filter(transporteur=user)
        if user.role == "chargeur":
            return queryset.filter(expedition__entreprise__gerant=user)
        return queryset.none()

    def perform_create(self, serializer):
        enterprise = getattr(self.request.user, "entreprise", None)
        if enterprise is None or enterprise.type_entreprise != "transporteur":
            raise PermissionDenied(
                "Un compte associé à une entreprise transporteur est requis."
            )
        serializer.save(transporteur=self.request.user)
