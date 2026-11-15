from django.urls import path
from VehiculesApp.views import (
    VehiculeListView,
    VehiculeCreateView,
    VehiculeUpdateView,
    VehiculeDeleteView,
)

urlpatterns = [
    path("create/", VehiculeCreateView.as_view(), name="vehicule_create"),
    path("list/", VehiculeListView.as_view(), name="vehicule_list"),
    path("<int:pk>/update/", VehiculeUpdateView.as_view(), name="vehicule_update"),
    path("<int:pk>/delete/", VehiculeDeleteView.as_view(), name="vehicule_delete"),
]