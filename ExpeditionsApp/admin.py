
from dbm import error
from math import exp

from django.contrib import admin, messages
from django.utils.html import format_html
from .models import Expedition
from django.utils import timezone
from django.core.exceptions import ValidationError
class EnRetardFilter(admin.SimpleListFilter):
    title = 'en retard'
    parameter_name = 'en_retard'

    def lookups(self, request, model_admin):
        return [
            ('oui', 'Oui'),
            ('non', 'Non'),
        ]

    def queryset(self, request, queryset):
        if self.value() == 'oui':
            return queryset.filter(
                status='publiee',
                date_souhaitee__lt=timezone.now().date()
            )

        if self.value() == 'non':
            return queryset.exclude(
                status='publiee',
                date_souhaitee__lt=timezone.now().date()
            )

        return queryset
    
@admin.register(Expedition)
class ExpeditionAdmin(admin.ModelAdmin):
    
    list_display = (
        "reference",
        "entreprise",
        "poids_kg",
        "status",
        "created_at",
        "updated_at",
    )
    @admin.action(description="cloturer les expeditions selectionnees ")
    def make_it_livree(self,request,queryset):
        liste=queryset.filter(status='en_cours')
        list_ignored_nbr=queryset.exclude(status='en_cours').count()
        compt=0
        errors=[]
        for exp in liste:
            exp.status='livree'
            try:
                exp.save()
                compt+=1
            except ValidationError as e:
                errors.append(f'Erreur lors de la mise à jour de l\'expédition {exp.reference}: {e.messages}')
        if compt:
            self.message_user(request,f"{compt} expédition(s) ont été mises à jour avec succès.",messages.SUCCESS)
        if list_ignored_nbr:
            self.message_user(request,f"{list_ignored_nbr} expédition(s) ont été ignorées car elles n'étaient pas en cours.",messages.WARNING)
            for error in errors:
                self.message_user(request,error,messages.ERROR)
    actions= ['make_it_livree']

    list_filter = (EnRetardFilter,"status")
    search_fields = ("reference", "entreprise__raison_sociale")
    ordering = ("-created_at",)
    date_hierarchy = "created_at"
    list_per_page = 25
    readonly_fields = ("reference", "created_at", "updated_at")
    fieldsets= (
        ('Informations de l\'expédition', {
            'fields': ('reference', 'entreprise', 'poids_kg', 'status')
        }),
        ('Date système', {
            'fields': ('created_at', 'updated_at')
        }),
    )
   

