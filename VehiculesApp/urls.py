from django.urls import path
from VehiculesApp.views import (
    VehiculeListView,
    vehiculeCreateView,
    vehiculeUpdateView,
    VehiculeDeleteView,
)

app_name = 'vehiculesApp'

urlpatterns = [
    path('create/', vehiculeCreateView.as_view(), name='create'),
    path('list/', VehiculeListView.as_view(), name='list'),
    path('update/<int:pk>/', vehiculeUpdateView.as_view(), name='update'),
    path('delete/<int:pk>/', VehiculeDeleteView.as_view(), name='delete'),
]