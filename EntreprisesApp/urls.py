from django.urls import path
from . import views

urlpatterns = [
    path("", views.EntrepriseListView.as_view(), name="entreprise_list"),
    path("create/", views.EntrepriseCreateView.as_view(), name="entreprise_create"),
    path("<int:pk>/", views.EntrepriseDetailView.as_view(), name="entreprise_detail"),
    path("<int:pk>/update/", views.EntrepriseUpdateView.as_view(), name="entreprise_update"),
    path("<int:pk>/delete/", views.EntrepriseDeleteView.as_view(), name="entreprise_delete"),
]