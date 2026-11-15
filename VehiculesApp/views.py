from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, ListView, UpdateView

from .forms import vehiculeForm
from .models import vehicules


class VehiculeListView(ListView):
    model = vehicules
    template_name = "vehicule/vehicule_list.html"
    context_object_name = "object_list"
    paginate_by = 10

    def get_queryset(self):
        user = self.request.user
        queryset = vehicules.objects.select_related("entreprise")
        if user.is_authenticated and user.role == "admin":
            pass
        elif user.is_authenticated and user.role == "transporteur":
            queryset = queryset.filter(entreprise__gerant=user)
        else:
            return vehicules.objects.none()
        query = self.request.GET.get("q", "").strip()
        vehicle_type = self.request.GET.get("type_vehicule", "")
        available = self.request.GET.get("disponible", "")
        if query:
            queryset = queryset.filter(immatriculation__icontains=query)
        if vehicle_type in dict(vehicules._meta.get_field("type_vehicule").choices):
            queryset = queryset.filter(type_vehicule=vehicle_type)
        if available in {"0", "1"}:
            queryset = queryset.filter(disponible=available == "1")
        return queryset.order_by("immatriculation")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["vehicules_url"] = reverse_lazy("vehicule_list")
        context["vehicule_create_url"] = reverse_lazy("vehicule_create")
        return context


class VehiculeAccessMixin(LoginRequiredMixin, UserPassesTestMixin):
    model = vehicules

    def test_func(self):
        return self.request.user.role in {"admin", "transporteur"}

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.request.user.role != "admin":
            queryset = queryset.filter(entreprise__gerant=self.request.user)
        return queryset


class VehiculeCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    model = vehicules
    form_class = vehiculeForm
    template_name = "vehicule/vehicule_form.html"
    success_url = reverse_lazy("vehicule_list")

    def test_func(self):
        return self.request.user.role in {"admin", "transporteur"}

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user
        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["vehicules_url"] = reverse_lazy("vehicule_list")
        return context


class VehiculeUpdateView(VehiculeAccessMixin, UpdateView):
    form_class = vehiculeForm
    template_name = "vehicule/vehicule_form.html"
    success_url = reverse_lazy("vehicule_list")

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user
        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["vehicules_url"] = reverse_lazy("vehicule_list")
        return context


class VehiculeDeleteView(VehiculeAccessMixin, DeleteView):
    template_name = "vehicule/vehicule_confirm_delete.html"
    success_url = reverse_lazy("vehicule_list")
