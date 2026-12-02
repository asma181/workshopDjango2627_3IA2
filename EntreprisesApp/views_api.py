from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import IsAuthenticatedOrReadOnly, SAFE_METHODS
from rest_framework.viewsets import ModelViewSet

from .models import entreprise
from .serializers import EntrepriseSerializer


class EntrepriseViewSet(ModelViewSet):
    serializer_class = EntrepriseSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        queryset = entreprise.objects.select_related("gerant")
        user = self.request.user
        if self.request.method in SAFE_METHODS or user.role == "admin":
            return queryset
        enterprise = getattr(user, "entreprise", None)
        if enterprise is None:
            return queryset.none()
        return queryset.filter(pk=enterprise.pk)

    def perform_create(self, serializer):
        user = self.request.user
        if getattr(user, "entreprise", None) is not None:
            raise PermissionDenied("Votre compte possède déjà une entreprise.")
        instance = serializer.save(gerant=user)
        if user.role != "admin":
            user.role = instance.type_entreprise
            user.save(update_fields=["role"])

    def perform_update(self, serializer):
        instance = serializer.save()
        if self.request.user.role != "admin":
            self.request.user.role = instance.type_entreprise
            self.request.user.save(update_fields=["role"])
