
from django.urls import path
from .views import detail_expedition,ExpeditionDetailView,ListeExpeditionsView

urlpatterns = [
    path("", ListeExpeditionsView.as_view(), name="liste_expeditions"),
    path("detail/<str:reference>/", ExpeditionDetailView.as_view(), name="expedition_detail"),
    
]
