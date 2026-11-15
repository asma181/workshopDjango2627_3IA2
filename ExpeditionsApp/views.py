from decimal import Decimal, InvalidOperation

from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import Count, Q
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.decorators.http import require_POST
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from EntreprisesApp.models import entreprise
from OffresApp.forms import OffreForm
from OffresApp.models import Offre
from .forms import ExpeditionForm
from .models import Expedition


def home(request, nom=None):
    from OffresApp.models import Offre

    context = {
        "latest": Expedition.objects.filter(status="publiee")
        .select_related("entreprise")
        .order_by("-created_at")[:6],
        "stats": {
            "expeditions": Expedition.objects.filter(status="publiee").count(),
            "transporteurs": entreprise.objects.filter(
                type_entreprise="transporteur"
            ).count(),
            "chargeurs": entreprise.objects.filter(type_entreprise="chargeur").count(),
            "offres": Offre.objects.count(),
        },
    }
    return render(request, "home.html", context)


class ListeExpeditionsView(ListView):
    model = Expedition
    template_name = "expedition/expedition_list.html"
    context_object_name = "object_list"
    paginate_by = 10

    def get_queryset(self):
        user = self.request.user
        queryset = Expedition.objects.select_related("entreprise").prefetch_related(
            "offres"
        )
        if user.is_authenticated and user.role == "admin":
            pass
        elif user.is_authenticated and user.role == "chargeur":
            queryset = queryset.filter(entreprise__gerant=user)
        else:
            queryset = queryset.filter(status="publiee")
            if user.is_authenticated and user.role == "transporteur":
                queryset = Expedition.objects.filter(
                    Q(status="publiee") | Q(offres__transporteur=user)
                ).distinct()
        query = self.request.GET.get("q", "").strip()
        status = self.request.GET.get("status", "")
        if query:
            queryset = queryset.filter(reference__icontains=query)
        if status in dict(Expedition._meta.get_field("status").choices):
            queryset = queryset.filter(status=status)
        max_weight = self.request.GET.get("poids_max", "").strip()
        if max_weight:
            try:
                queryset = queryset.filter(poids_kg__lte=Decimal(max_weight))
            except InvalidOperation:
                pass
        return queryset.order_by("-created_at")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["expedition_create_url"] = reverse_lazy("expedition_create")
        return context


class ExpeditionDetailView(DetailView):
    model = Expedition
    template_name = "expedition/expedition_detail.html"
    context_object_name = "object"

    def get_object(self, queryset=None):
        reference = self.kwargs["reference"]
        filters = {"pk": reference} if reference.isdigit() else {"reference": reference}
        return get_object_or_404(
            Expedition.objects.select_related("entreprise").prefetch_related(
                "offres__transporteur__entreprise", "offres__vehicule"
            ),
            **filters,
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        expedition = self.object
        user = self.request.user
        context["expeditions_url"] = reverse_lazy("expedition_list")
        if user.is_authenticated and user.role == "transporteur":
            context["mon_offre"] = expedition.offres.filter(
                transporteur=user
            ).first()
            if expedition.status == "publiee" and not context["mon_offre"]:
                context["form"] = OffreForm(user=user, expedition=expedition)
                context["offre_action"] = (
                    f"{reverse_lazy('offre_create')}?expedition={expedition.pk}"
                )
        return context


class ExpeditionFormMixin(LoginRequiredMixin, UserPassesTestMixin):
    model = Expedition
    form_class = ExpeditionForm
    template_name = "expedition/expedition_form.html"

    def test_func(self):
        user = self.request.user
        return user.role in {"admin", "chargeur"}

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user
        return kwargs

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.request.user.role != "admin":
            queryset = queryset.filter(entreprise__gerant=self.request.user)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["expeditions_url"] = reverse_lazy("expedition_list")
        return context


class ExpeditionCreateView(ExpeditionFormMixin, CreateView):
    success_url = reverse_lazy("expedition_list")


class ExpeditionUpdateView(ExpeditionFormMixin, UpdateView):
    success_url = reverse_lazy("expedition_list")


class ExpeditionDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Expedition
    template_name = "expedition/expedition_confirm_delete.html"
    success_url = reverse_lazy("expedition_list")

    def test_func(self):
        return self.request.user.role in {"admin", "chargeur"}

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.request.user.role != "admin":
            queryset = queryset.filter(entreprise__gerant=self.request.user)
        return queryset


@require_POST
def avancer_expedition(request, pk):
    expedition = get_object_or_404(Expedition, pk=pk)
    if not request.user.is_authenticated or request.user.role != "transporteur":
        return HttpResponseForbidden()
    accepted_offer = expedition.offres.filter(
        transporteur=request.user, status="acceptee"
    ).exists()
    if not accepted_offer:
        return HttpResponseForbidden()
    if expedition.status == "attribuee":
        expedition.status = "en_cours"
    elif expedition.status == "en_cours":
        expedition.status = "livree"
    else:
        return HttpResponseForbidden()
    expedition.save()
    return redirect("expedition_detail", reference=expedition.pk)
