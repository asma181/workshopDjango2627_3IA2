
from django.urls import path
from .views import (
    ExpeditionCreateView,
    ExpeditionDeleteView,
    ExpeditionDetailView,
    ExpeditionUpdateView,
    ListeExpeditionsView,
    avancer_expedition,
)

urlpatterns = [
    path("", ListeExpeditionsView.as_view(), name="expedition_list"),
    path("", ListeExpeditionsView.as_view(), name="liste_expeditions"),
    path("create/", ExpeditionCreateView.as_view(), name="expedition_create"),
    path("detail/<str:reference>/", ExpeditionDetailView.as_view(), name="expedition_detail"),
    path("<int:pk>/update/", ExpeditionUpdateView.as_view(), name="expedition_update"),
    path("<int:pk>/delete/", ExpeditionDeleteView.as_view(), name="expedition_delete"),
    path("<int:pk>/advance/", avancer_expedition, name="expedition_avancer"),
]
