from django.urls import path

from . import views

urlpatterns = [
    path("", views.OffreListView.as_view(), name="offre_list"),
    path("ajouter/", views.OffreCreateView.as_view(), name="offre_create"),
    path("<int:pk>/update/", views.OffreUpdateView.as_view(), name="offre_update"),
    path("<int:pk>/delete/", views.OffreDeleteView.as_view(), name="offre_delete"),
    path("<int:pk>/accept/", views.accepter_offre, name="offre_accepter"),
    path("<int:pk>/withdraw/", views.retirer_offre, name="offre_retirer"),
]
