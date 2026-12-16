# L2T2C6: context processor propriu; dictionarul intors ajunge in toate template-urile (Curs 2, slide 22-24)

# L7T4: logging (Curs 7, slide 35)
import logging
# L2T2C6: anul curent, pentru copyright
from datetime import datetime

# L2T2C6: datele firmei din settings.py (Curs 3, slide 23)
from django.conf import settings
# L7T4: eroarea aruncata cand baza de date nu raspunde
from django.db import DatabaseError

# L4T3C8: modelul categoriilor, pentru meniu
from .models import Categorie

# L7T4: logger-ul aplicatiei, configurat in LOGGING din settings.py (Curs 7, slide 34-35)
logger = logging.getLogger('tenis_masa')


def procesare(request):
    # L4T3C8: categoriile din meniu, din baza de date, doar cele cu produse (filter, Curs 4, slide 21)
    try:
        # list() executa interogarea aici; altfel ar rula abia in template, in afara blocului try
        categorii_cu_produse = list(Categorie.objects.filter(produse__isnull=False).distinct())
    except DatabaseError as e:
        # L7T4 CRITICAL: baza de date inaccesibila, deci nu merge tot site-ul (exemplul din Curs 7, slide 28)
        logger.critical("Baza de date nu raspunde: " + str(e))
        categorii_cu_produse = []

    # L2T2C6: copyright-ul si datele firmei, pentru footer (Curs 2, slide 24)
    return {
        'copyright': '© ' + str(datetime.now().year) + ' ' + settings.DATE_FIRMA["nume"] + '. Toate drepturile rezervate.',
        'firma': settings.DATE_FIRMA,
        'categorii_meniu': categorii_cu_produse,
    }
