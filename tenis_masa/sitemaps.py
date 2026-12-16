# L9T1: partile sitemap-ului definite ca clase (Curs 9, slide 21-25); produsele sunt in urls.py, cu GenericSitemap
from django.contrib.sitemaps import Sitemap
from django.urls import reverse
from .models import Categorie


# L9T1: paginile categoriilor; adresele vin din get_absolute_url (Curs 9, slide 23-24)
class CategorieSitemap(Sitemap):
    changefreq = "weekly"
    priority = 0.8

    def items(self):
        return Categorie.objects.all()


# L9T1: paginile statice, care nu depind de logarea utilizatorilor (Curs 9, slide 25)
class VederiStaticeSitemap(Sitemap):
    changefreq = "monthly"
    priority = 0.5

    def items(self):
        # numele rutelor din urls.py
        return ['index', 'produse', 'despre', 'istoric', 'contact']

    def location(self, item):
        return reverse(item)
