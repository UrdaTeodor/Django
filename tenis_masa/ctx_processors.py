# L2T2C6: context processor propriu; dictionarul intors ajunge in toate template-urile (Curs 2, slide 22-24)

# L2T2C6: anul curent, pentru copyright
from datetime import datetime

# L2T2C6: datele firmei din settings.py (Curs 3, slide 23)
from django.conf import settings

# L4T3C8: modelul categoriilor, pentru meniu
from .models import Categorie


def procesare(request):
    # L4T3C8: categoriile din meniu, din baza de date, doar cele cu produse (filter, Curs 4, slide 21)
    categorii_cu_produse = Categorie.objects.filter(produse__isnull=False).distinct()

    # L2T2C6: copyright-ul si datele firmei, pentru footer (Curs 2, slide 24)
    return {
        'copyright': '© ' + str(datetime.now().year) + ' ' + settings.DATE_FIRMA["nume"] + '. Toate drepturile rezervate.',
        'firma': settings.DATE_FIRMA,
        'categorii_meniu': categorii_cu_produse,
    }
