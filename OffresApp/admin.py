
from django.contrib import admin
from django.utils.html import format_html
from .models import Offre


@admin.register(Offre)
class OffreAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "expedition",
        "transporteur",
        "vehicule",
        "prix",
        "delai_jours",
        "date_proposition",
        "created_at",
        "updated_at",
        "status_colore",
        "status",
    )

    list_filter = ("status", "date_proposition")

    search_fields = (
        "expedition__reference",
        "transporteur__username",
        "transporteur__email",
        "vehicule__immatriculation",
    )

    ordering = ("-date_proposition",)
    date_hierarchy = "date_proposition"
    list_per_page = 25

    autocomplete_fields = ("expedition", "transporteur", "vehicule")

    fieldsets = (
        ("Informations de l'offre", {
            "fields": (
                "expedition",
                "transporteur",
                "vehicule",
                "prix",
                "delai_jours",
                "status",
            )
        }),
        ("Suivi du status", {
            "fields": ("status_colore",)
        }),
        ("Date système", {
            "fields": (
                "date_proposition",
                "created_at",
                "updated_at",
            )
        }),
    )

    readonly_fields = (
        "status_colore",
        "date_proposition",
        "created_at",
        "updated_at",
    )

    @admin.display(description="status")
    def status_colore(self, obj):
        couleurs = {
            "proposee": "#F0AD4E",
            "acceptee": "#5CB85C",
            "refusee": "#D9534F",
            "retiree": "#777777",
        }

        if obj is None:
            return "-"

        return format_html(
            '<span style="color:white;background:{};padding:3px 8px;'
            'border-radius:4px;">{}</span>',
            couleurs.get(obj.status, "#999"),
            obj.get_status_display(),
        )
