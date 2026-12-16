# L2T1C5: re_path, pentru rute cu expresii regulate (Curs 2, slide 6)
from django.urls import path, re_path
# L9T1: sitemap (Curs 9, slide 26 si 28)
from django.contrib.sitemaps import GenericSitemap
from django.contrib.sitemaps.views import sitemap
from . import views
from .models import Produs
from .sitemaps import CategorieSitemap, VederiStaticeSitemap

# L9T1: paginile produselor, cu GenericSitemap (Curs 9, slide 28);
# adresele vin din get_absolute_url, iar data (lastmod) din data_adaugare
info_produse = {
    'queryset': Produs.objects.all(),
    'date_field': 'data_adaugare',
}
sitemap_produse = GenericSitemap(
    info_produse,
    priority=0.7,
    changefreq='weekly'
)

# L9T1: toate partile sitemap-ului (Curs 9, slide 26)
sitemaps = {
    'produse': sitemap_produse,
    'categorii': CategorieSitemap,
    'static': VederiStaticeSitemap,
}

# Rutele aplicatiei (Curs 1, slide 25-27); numele lor sunt folosite cu tagul url (Curs 2, slide 15)
urlpatterns = [
    # L1T1C2: pagina principala si pagina /info
    path("", views.index, name="index"),
    path("info", views.info, name="info"),
    # L2T1C1, L2T1C2, L2T1C3, L2T1C4: pagina /log
    path("log", views.log, name="log"),
    # L2T1C5: /accesare[id], cu re_path si parametru cu nume (Curs 2, slide 7)
    re_path(r'^accesare(?P<id>\d+)$', views.accesare, name="accesare"),
    # L2T1C5: paginile /despre si /istoric
    path("despre", views.despre, name="despre"),
    path("istoric", views.istoric, name="istoric"),
    # L2T2C10: paginile neterminate merg la acelasi view, in_lucru (Curs 1, slide 25)
    path("cos-virtual", views.in_lucru, name="cos_virtual"),
    path("turnee", views.in_lucru, name="turnee"),
    path("ghid", views.in_lucru, name="ghid"),
    # L4T3C1: pagina cu toate produsele
    path("produse", views.produse, name="produse"),
    # L4T3C2: pagina unui produs (ruta dinamica cu <int:...>, Curs 1, slide 27)
    path("produs/<int:id>", views.produs, name="produs"),
    # L4T3C7: paginile categoriilor; convertorul path accepta si nume cu "/" (Curs 1, slide 25)
    path("categorii/<path:nume_categorie>", views.categorie, name="categorie"),
    # L5T3: pagina de contact si pagina /mesaje
    path("contact", views.contact, name="contact"),
    path("mesaje", views.mesaje, name="mesaje"),
    # L5T4: pagina de adaugare a unui produs (ModelForm)
    path("adauga-produs", views.adauga_produs, name="adauga_produs"),
    # exemplul de paginare din curs (Curs 4, slide 29), pe modelul Ambalaj
    path("ambalaje", views.afisare_produse, name="ambalaje"),
    # L8T1: pagina de test pentru eroarea 403
    path("interzis", views.interzis, name="interzis"),
    # L9T1: sitemap-ul (Curs 9, slide 26)
    path('sitemap.xml', sitemap, {'sitemaps': sitemaps}, name='django.contrib.sitemaps.views.sitemap'),
]
