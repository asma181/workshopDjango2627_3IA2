
from rest_framework import permissions


class IsChargeur(permissions.BasePermission):
    message = "Réservé aux chargeurs."

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role == "chargeur"
        )


class IsOwnerEntrepriseOrAdmin(permissions.BasePermission):
    message = "Vous n'êtes pas propriétaire de cette ressource."

    def has_object_permission(self, request, view, obj):
        user = request.user

        if not user or not user.is_authenticated:
            return False

        # L'administrateur peut accéder à toutes les expéditions.
        if user.role == "admin":
            return True

        # Vérifier que l'utilisateur possède une entreprise.
        enterprise = getattr(user, "entreprise", None)

        if enterprise is None:
            return False

        # Vérifier que l'entreprise correspond à celle de l'expédition.
        return obj.entreprise == enterprise
