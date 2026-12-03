# L4T1C10: csv si json, pentru export (Curs 4, slide 9; Curs 5, slide 41)
import csv
import json

from django.contrib import admin
# L4T1C2, L4T1C10: HttpResponse pentru export, format_html pentru coloana formatata (Curs 4, slide 6)
from django.http import HttpResponse
from django.utils.html import format_html

# L3T2: modelele inregistrate in admin (Curs 3, slide 47)
from .models import Ambalaj, Categorie, Brand, Produs, VariantaProdus, Turneu, Departament, TipMesaj


# L4T1C8: titlurile adminului (Curs 4, slide 15)
admin.site.site_header = "Panou de administrare TopSpin"
admin.site.site_title = "Admin TopSpin"
admin.site.index_title = "Bine ai venit in panoul de administrare"
# "View site" duce la /tenis_masa/ (radacina / nu are pagina)
admin.site.site_url = "/tenis_masa/"


# L3T2, L4T1: configurarea produselor in admin (Curs 4, slide 3-7)
class ProdusAdmin(admin.ModelAdmin):
    # L4T1C1: coloanele listarii, inclusiv tara brandului prin "__" (Curs 4, slide 3 si 7)
    list_display = ('nume', 'categorie', 'pret_formatat', 'stoc', 'brand', 'brand__tara_origine')
    # L4T1C5: filtre laterale (list_filter, Curs 4, slide 7)
    list_filter = ('categorie', 'brand')
    # L4T1C3: cautare dupa doua campuri, cu text explicativ (Curs 4, slide 4 si 7)
    search_fields = ('nume', 'descriere')
    search_help_text = "Cauta dupa nume sau dupa descriere."
    # L4T1C4: ordonare descrescatoare dupa pret (Curs 4, slide 4 si 7)
    ordering = ('-pret',)
    # L4T1C6: 5 produse pe pagina (list_per_page, Curs 4, slide 4 si 7)
    list_per_page = 5
    # L4T1C7: doua sectiuni; a doua, cu campurile optionale, se poate restrange (Curs 4, slide 11)
    fieldsets = (
        ('Date generale', {
            'fields': ('nume', 'categorie', 'pret', 'stoc', 'nivel_jucator')
        }),
        ('Detalii optionale', {
            'fields': ('descriere', 'brand', 'ambalaj', 'greutate', 'imagine', 'taguri'),
            'classes': ('collapse',), #sectiune care se poate deschide/ascunde
        }),
    )
    # L4T1C10: actiunile de export (Curs 4, slide 9)
    actions = ['export_csv_produse', 'export_json_produse']

    # L4T1C2: pretul ingrosat, cu rosu (Curs 4, slide 6)
    @admin.display(
        description="Pret",
        ordering='pret'
    )
    def pret_formatat(self, obj):
        return format_html('<b style="color: red;">{} lei</b>', obj.pret)

    # L4T1C10: export CSV (dupa Curs 4, slide 9)
    @admin.action(description="Exporta produsele selectate in format CSV")
    def export_csv_produse(self, request, queryset):
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="produse.csv"'

        writer = csv.writer(response)
        writer.writerow(['Nume', 'Categorie', 'Pret', 'Stoc'])

        for produs in queryset:
            writer.writerow([
                produs.nume,
                produs.categorie.nume,
                produs.pret,
                produs.stoc
            ])
        return response

    # L4T1C10: export JSON (json.dumps, Curs 5, slide 41)
    @admin.action(description="Exporta produsele selectate in format JSON")
    def export_json_produse(self, request, queryset):
        lista = []
        produse_selectate = list(queryset)
        for i in range(len(produse_selectate)):
            lista.append({
                "nume": produse_selectate[i].nume,
                "categorie": produse_selectate[i].categorie.nume,
                "pret": str(produse_selectate[i].pret),
                "stoc": produse_selectate[i].stoc,
            })
        response = HttpResponse(json.dumps({"produse": lista}, indent=4, ensure_ascii=False), content_type='application/json')
        response['Content-Disposition'] = 'attachment; filename="produse.json"'
        return response


# L4T1C3: cautare dupa doua campuri si text explicativ, la fiecare model (Curs 4, slide 3, 4 si 7)
class CategorieAdmin(admin.ModelAdmin):
    search_fields = ('nume', 'descriere')
    search_help_text = "Cauta dupa nume sau dupa descriere."


class BrandAdmin(admin.ModelAdmin):
    search_fields = ('nume', 'tara_origine')
    search_help_text = "Cauta dupa nume sau dupa tara de origine."


class AmbalajAdmin(admin.ModelAdmin):
    search_fields = ('nume', 'descriere')
    search_help_text = "Cauta dupa nume sau dupa descriere."


class VariantaProdusAdmin(admin.ModelAdmin):
    search_fields = ('cod', 'produs__nume')
    search_help_text = "Cauta dupa cod sau dupa numele produsului."


class TurneuAdmin(admin.ModelAdmin):
    search_fields = ('nume', 'oras')
    search_help_text = "Cauta dupa nume sau dupa oras."


class DepartamentAdmin(admin.ModelAdmin):
    search_fields = ('nume', 'email')
    search_help_text = "Cauta dupa nume sau dupa e-mail."


class TipMesajAdmin(admin.ModelAdmin):
    search_fields = ('nume', 'departamente__nume')
    search_help_text = "Cauta dupa nume sau dupa un departament."


# L3T2: inregistrarea modelelor in admin (Curs 3, slide 47; Curs 4, slide 7)
admin.site.register(Ambalaj, AmbalajAdmin)
admin.site.register(Categorie, CategorieAdmin)
admin.site.register(Brand, BrandAdmin)
admin.site.register(Produs, ProdusAdmin)
admin.site.register(VariantaProdus, VariantaProdusAdmin)
admin.site.register(Turneu, TurneuAdmin)
admin.site.register(Departament, DepartamentAdmin)
admin.site.register(TipMesaj, TipMesajAdmin)
