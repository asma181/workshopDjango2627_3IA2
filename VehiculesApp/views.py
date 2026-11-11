from django.views.generic import CreateView, ListView, UpdateView, DeleteView
from VehiculesApp.forms import vehiculeForm
from .models import vehicules
from django.urls import reverse_lazy

class vehiculeCreateView(CreateView):
    model = vehicules
    template_name = 'vehicules/vehicule_form.html'
    success_url = reverse_lazy('vehiculesApp:list')
    form_class = vehiculeForm


class VehiculeListView(ListView):
    model = vehicules
    template_name = 'vehicules/list.html'
    context_object_name = 'vehicules'


class vehiculeUpdateView(UpdateView):
    model = vehicules
    form_class = vehiculeForm
    template_name = 'vehicules/vehicule_form.html'
    success_url = reverse_lazy('vehiculesApp:list')


class VehiculeDeleteView(DeleteView):
    model = vehicules
    template_name = 'vehicules/vehicule_confirm_delete.html'
    success_url = reverse_lazy('vehiculesApp:list')