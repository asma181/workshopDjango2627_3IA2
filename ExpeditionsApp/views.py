
from django.shortcuts import render
from .models import Expedition
from django.shortcuts import get_object_or_404
from django.http import HttpResponse
from django.views.generic import ListView,DetailView

# Create your views here.
def home(request, nom="asma"):
    return HttpResponse(f"Welcome to homepage, {nom}")

def homeWithName(request, nom):
    return HttpResponse(f"Welcome to homepage, {nom}")
"""
def liste_expeditions(request):
    expeditions = (
        Expedition.objects
        .filter(status='publiee')
        .select_related('entreprise')
        .order_by('-created_at')
    )

    return render(
        request,
        'expeditions/liste.html',
        {'expeditions': expeditions}
    )
"""
class ListeExpeditionsView(ListView):
    model = Expedition
    template_name = 'expeditions/liste.html'
    context_object_name = 'expeditions'
    def get_queryset(self):
        return (
            Expedition.objects
            .filter(status='publiee')
            .select_related('entreprise')
            .order_by('-created_at')
        )



def detail_expedition(request, reference):
    expedition = get_object_or_404(Expedition, reference=reference)
    offres = (
expedition.offre_set
        .select_related('transporteur', 'vehicule')
        .order_by('-date_proposition')
    )
    return render(request, 'expeditions/detail.html', {'expedition': expedition, 'offres': offres},)


class ExpeditionDetailView(DetailView):
    model = Expedition
    template_name = 'expeditions/detail.html'
    context_object_name = 'expedition'
    slug_field = 'reference'
    slug_url_kwarg = 'reference'
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['offres'] = (
        self.object.offres # Or related_name
        .select_related('transporteur', 'vehicule')
        )
        return context


