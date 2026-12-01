from django.contrib.auth import login
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import Q
from django.urls import reverse_lazy
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    FormView,
    ListView,
    UpdateView,
)

from .forms import EntrepriseForm, UtilsateurCreationForm
from .models import Utilsateur, entreprise


class SignUpView(CreateView):
    model = Utilsateur
    form_class = UtilsateurCreationForm
    template_name = "registration/inscription.html"
    success_url = reverse_lazy("home")

    def form_valid(self, form):
        response = super().form_valid(form)
        login(self.request, form.instance)
        return response


class EntrepriseListView(ListView):
    model = entreprise
    template_name = "entreprise/entreprise_list.html"
    context_object_name = "object_list"
    paginate_by = 10

    def get_queryset(self):
        queryset = entreprise.objects.select_related("gerant").order_by("-created_at")
        query = self.request.GET.get("q", "").strip()
        type_entreprise = self.request.GET.get("type_entreprise", "")
        if query:
            queryset = queryset.filter(
                Q(raison_sociale__icontains=query)
                | Q(matricule_fiscale__icontains=query)
            )
        if type_entreprise in {"chargeur", "transporteur"}:
            queryset = queryset.filter(type_entreprise=type_entreprise)
        return queryset


class EntrepriseAccessMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        return self.request.user.role in {"admin", "chargeur", "transporteur"}


class EntrepriseCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    model = entreprise
    form_class = EntrepriseForm
    template_name = "entreprise/entreprise_form.html"
    success_url = reverse_lazy("expedition_list")

    def test_func(self):
        return getattr(self.request.user, "entreprise", None) is None

    def form_valid(self, form):
        form.instance.gerant = self.request.user
        response = super().form_valid(form)
        if self.request.user.role != "admin":
            self.request.user.role = self.object.type_entreprise
            self.request.user.save(update_fields=["role"])
        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["entreprises_url"] = reverse_lazy("entreprise_list")
        return context


class EntrepriseDetailView(DetailView):
    model = entreprise
    template_name = "entreprise/entreprise_detail.html"
    context_object_name = "object"

    def get_queryset(self):
        return entreprise.objects.select_related("gerant").prefetch_related(
            "vehicules", "expeditions"
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["entreprises_url"] = reverse_lazy("entreprise_list")
        return context


class EntrepriseUpdateView(EntrepriseAccessMixin, UpdateView):
    model = entreprise
    form_class = EntrepriseForm
    template_name = "entreprise/entreprise_form.html"
    success_url = reverse_lazy("entreprise_list")

    def form_valid(self, form):
        response = super().form_valid(form)
        if self.request.user.role != "admin":
            self.request.user.role = self.object.type_entreprise
            self.request.user.save(update_fields=["role"])
        return response

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.request.user.role != "admin":
            queryset = queryset.filter(gerant=self.request.user)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["entreprises_url"] = reverse_lazy("entreprise_list")
        return context


class EntrepriseDeleteView(EntrepriseAccessMixin, DeleteView):
    model = entreprise
    template_name = "entreprise/entreprise_confirm_delete.html"
    success_url = reverse_lazy("entreprise_list")

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.request.user.role != "admin":
            queryset = queryset.filter(gerant=self.request.user)
        return queryset
