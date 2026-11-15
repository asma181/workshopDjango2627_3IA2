from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views.decorators.http import require_POST
from django.views.generic import CreateView, DeleteView, ListView, UpdateView

from ExpeditionsApp.models import Expedition
from .forms import OffreForm
from .models import Offre


class OffreListView(LoginRequiredMixin, ListView):
    model = Offre
    template_name = "offre/offre_list.html"
    context_object_name = "object_list"
    paginate_by = 10

    def get_queryset(self):
        user = self.request.user
        queryset = Offre.objects.select_related(
            "expedition", "transporteur__entreprise", "vehicule"
        )
        if user.role == "transporteur":
            queryset = queryset.filter(transporteur=user)
        elif user.role == "chargeur":
            queryset = queryset.filter(expedition__entreprise__gerant=user)
        elif user.role != "admin":
            return Offre.objects.none()
        status = self.request.GET.get("status", "")
        if status in dict(Offre.STATUT_CHOICES):
            queryset = queryset.filter(status=status)
        return queryset.order_by("-date_proposition", "-pk")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["offres_url"] = reverse_lazy("offre_list")
        context["expeditions_url"] = reverse_lazy("expedition_list")
        return context


class OffreCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    model = Offre
    form_class = OffreForm
    template_name = "offre/offre_form.html"

    def test_func(self):
        return self.request.user.role == "transporteur"

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user
        kwargs["expedition"] = self.get_expedition()
        return kwargs

    def get_expedition(self):
        if not hasattr(self, "_expedition"):
            expedition_id = self.request.GET.get("expedition")
            self._expedition = (
                get_object_or_404(Expedition, pk=expedition_id)
                if expedition_id
                else None
            )
        return self._expedition

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["expedition"] = self.get_expedition()
        context["offres_url"] = reverse_lazy("offre_list")
        return context

    def form_valid(self, form):
        expedition = form.cleaned_data["expedition"]
        if expedition.status != "publiee":
            form.add_error(None, "Cette expédition n'accepte plus d'offres.")
            return self.form_invalid(form)
        form.instance.expedition = expedition
        form.instance.transporteur = self.request.user
        form.save()
        return redirect("expedition_detail", reference=expedition.pk)


class OffreOwnerMixin(LoginRequiredMixin, UserPassesTestMixin):
    model = Offre

    def get_queryset(self):
        queryset = super().get_queryset().select_related("expedition")
        if self.request.user.role != "admin":
            queryset = queryset.filter(transporteur=self.request.user)
        return queryset

    def test_func(self):
        return self.request.user.role in {"admin", "transporteur"}


class OffreUpdateView(OffreOwnerMixin, UpdateView):
    form_class = OffreForm
    template_name = "offre/offre_form.html"
    success_url = reverse_lazy("offre_list")

    def get_queryset(self):
        return super().get_queryset().filter(status="proposee")

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user
        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["expedition"] = self.object.expedition
        context["offres_url"] = reverse_lazy("offre_list")
        return context


class OffreDeleteView(OffreOwnerMixin, DeleteView):
    template_name = "offre/offre_confirm_delete.html"
    success_url = reverse_lazy("offre_list")


@require_POST
def accepter_offre(request, pk):
    if not request.user.is_authenticated:
        return HttpResponseForbidden()
    offer = get_object_or_404(
        Offre.objects.select_related("expedition__entreprise"), pk=pk
    )
    if request.user.role != "admin" and (
        request.user.role != "chargeur"
        or offer.expedition.entreprise.gerant_id != request.user.pk
    ):
        return HttpResponseForbidden()
    if offer.status != "proposee" or offer.expedition.status != "publiee":
        return HttpResponseForbidden()
    offer.status = "acceptee"
    offer.save()
    return redirect("expedition_detail", reference=offer.expedition_id)


@require_POST
def retirer_offre(request, pk):
    if not request.user.is_authenticated:
        return HttpResponseForbidden()
    offer = get_object_or_404(Offre.objects.select_related("expedition"), pk=pk)
    if request.user.role != "admin" and offer.transporteur_id != request.user.pk:
        return HttpResponseForbidden()
    if offer.status != "proposee":
        return HttpResponseForbidden()
    offer.status = "retiree"
    offer.save()
    return redirect("expedition_detail", reference=offer.expedition_id)
