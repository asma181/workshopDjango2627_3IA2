
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.forms import UserCreationForm
from .models import entreprise, Utilsateur
from VehiculesApp.models import vehicules

admin.site.site_header = "TransConnect Administration"
admin.site.site_title = "TransConnect"
admin.site.index_title = "Gestion de la plateforme TransConnect"

@admin.register(Utilsateur)
class UtilsateurAdmin(admin.ModelAdmin):
    

    list_display = (
        "user_id", "username", "email", "role",
        "telephone", "created_at", "updated_at",
    )

    list_filter = ("role", "is_active", "created_at")
    search_fields = ("user_id", "username", "email", "telephone")
    ordering = ("username",)

    fieldsets = UserAdmin.fieldsets + (
        ("Informations supplémentaires", {
            "fields": ("role", "telephone", "created_at", "updated_at"),
        }),
    )



    readonly_fields = ("user_id", "created_at", "updated_at")

class vehiculeInline(admin.TabularInline):
     model = vehicules
     fields=("immatriculation",'type_vehicule','capacite_kg')
@admin.register(entreprise)
class EntrepriseAdmin(admin.ModelAdmin):
    inlines=  [vehiculeInline]
    list_display = (
        "raison_sociale",
        "matricule_fiscale",
        "type_entreprise",
        "gerant",
        "created_at",
        "updated_at",
    )
    list_filter = ("type_entreprise",)
    search_fields = ("raison_sociale", "matricule_fiscale")
    ordering = ("raison_sociale",)
    list_per_page = 25
    readonly_fields = ("created_at", "updated_at")
    fieldsets = (
        ('Identité de l’entreprise', {
            'fields': ('raison_sociale', 'matricule_fiscale')
        }),
        ('Contact', {
            'fields': ('adresse', 'gerant')
        }),
        ('Date système', {
            'fields': ('created_at', 'updated_at')
        }),
    )

