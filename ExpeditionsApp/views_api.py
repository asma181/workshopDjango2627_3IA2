from rest_framework import viewsets
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import SAFE_METHODS, IsAuthenticatedOrReadOnly

from .serializers import ExpeditionSerializer
from .models import Expedition


class ExpeditionViewSet(viewsets.ModelViewSet):
    serializer_class = ExpeditionSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        queryset = Expedition.objects.select_related("entreprise")
        user = self.request.user
        if self.request.method in SAFE_METHODS:
            if user.is_authenticated and user.role == "admin":
                return queryset
            if user.is_authenticated and user.role == "chargeur":
                enterprise = getattr(user, "entreprise", None)
                if enterprise is not None:
                    return queryset.filter(entreprise=enterprise)
            return queryset.filter(status="publiee")

        if user.is_authenticated and user.role == "admin":
            return queryset
        enterprise = getattr(user, "entreprise", None)
        if enterprise is None or enterprise.type_entreprise != "chargeur":
            return queryset.none()
        return queryset.filter(entreprise=enterprise)

    def perform_create(self, serializer):
        enterprise = getattr(self.request.user, "entreprise", None)
        if enterprise is None or enterprise.type_entreprise != "chargeur":
            raise PermissionDenied(
                "Un compte associé à une entreprise chargeur est requis."
            )
        serializer.save(entreprise=enterprise)
