
from django.urls import path
from .views import detail_expedition, liste_expeditions

urlpatterns = [
    path("", liste_expeditions, name="liste_expeditions"),
    path("detail/<str:reference>/", detail_expedition, name="detail_expedition"),
    path("<str:reference>/", detail_expedition, name="detail_expedition"),
]
