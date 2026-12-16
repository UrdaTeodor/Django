# L1T1C3: datetime, pentru data si ora accesarii
from datetime import datetime
# L5T3C5: json pentru fisierele cu mesaje (Curs 5, slide 38-41); os si time pentru foldere si timestamp
import os
import json
import time
# L7T4: logging (Curs 7, slide 35)
import logging
# L4T3C6: urlencode, pentru linkurile care pastreaza filtrele
from urllib.parse import urlencode

# Paginator (Curs 4, slide 29)
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
# Ambalaj, pentru exemplul de paginare (Curs 4, slide 29)
from .models import Ambalaj
# L2: render (Curs 2, slide 13); L5T3, L5T4: redirect dupa formular (Curs 5, slide 7 si 11)
from django.shortcuts import render, redirect
# L4T3: constantele din settings.py (Curs 3, slide 23)
from django.conf import settings
# L5T1: framework-ul de mesaje (Curs 5, slide 5).
from django.contrib import messages
# L5T3C4b: escape, ca mesajul sa nu poata introduce cod HTML in pagina
from django.utils.html import escape
# L8T1: raspunsul cu codul de status 403 (Curs 8, slide 26-27)
from django.http import HttpResponseForbidden

# L4, L5: modelele si formularele (Curs 4, slide 29; Curs 5, slide 11)
from .models import Produs, Categorie, TipMesaj, Departament
from .forms import FiltruProduseForm, ContactForm, ProdusForm, genereaza_cod_cerere, calculeaza_varsta

# L7T4: logger-ul aplicatiei, configurat in LOGGING din settings.py (Curs 7, slide 34-35)
logger = logging.getLogger('tenis_masa')

# L1T1C3: zilele si lunile in romana
ZILE = ["Luni", "Marti", "Miercuri", "Joi", "Vineri", "Sambata", "Duminica"]
LUNI = ["Ianuarie", "Februarie", "Martie", "Aprilie", "Mai", "Iunie", "Iulie",
        "August", "Septembrie", "Octombrie", "Noiembrie", "Decembrie"]


# L1T1C3: numar pe doua cifre (ore, minute, secunde)
def doua_cifre(numar):
    # 7 -> "07", 12 -> "12"
    if numar < 10:
        return "0" + str(numar)
    return str(numar)


# L1T1C3, L1T1C7: data in romana, dupa un format strftime; refolosita de calculeaza_data(), fara cod duplicat
def data_romana(data, format):
    text = format
    text = text.replace("%A", ZILE[data.weekday()])  # weekday(): 0 = luni
    text = text.replace("%d", str(data.day))
    text = text.replace("%B", LUNI[data.month - 1])  # month: 1 = ianuarie
    text = text.replace("%Y", str(data.year))
    text = text.replace("%H", doua_cifre(data.hour))
    text = text.replace("%M", doua_cifre(data.minute))
    text = text.replace("%S", doua_cifre(data.second))
    # celelalte coduri (%m, %y...) raman pentru strftime
    return data.strftime(text)


# L1T1C4: accesarile de la pornirea serverului (adaugate de middleware)
accesari = []


# L1T1C4: o accesare (id, ip_client, url, parametri, data); id-ul creste automat
class Accesare:
    ultimul_id = 0

    def __init__(self, ip_client, url, parametri=None, query_string=""):
        Accesare.ultimul_id += 1
        self.id = Accesare.ultimul_id
        self.ip_client = ip_client
        self.url = url  # fara query string
        if parametri is None:
            self.parametri = {}
        else:
            self.parametri = parametri
        # L1T1C6: query string-ul original (pastreaza parametrii repetati)
        self.query_string = query_string
        self.data = datetime.now()

    # L1T1C5: tupluri (parametru, valoare), None cand lipseste valoarea (Curs 1, slide 26 si 29)
    def lista_parametri(self):
        lista = []
        for nume in self.parametri:
            valoare = self.parametri[nume]
            if valoare == "":  # parametru fara valoare, ex: ?data
                valoare = None
            lista.append((nume, valoare))
        return lista

    # L1T1C6: url-ul complet, cu query string (Curs 1, slide 29)
    def string_url(self):
        text = self.url
        # query string-ul original, daca exista
        if self.query_string != "":
            return text + "?" + self.query_string
        separator = "?"  # primul parametru vine dupa "?", restul dupa "&"
        for nume in self.parametri:
            text += separator + nume + "=" + self.parametri[nume]
            separator = "&"
        return text

    # L1T1C6: pagina din aplicatie (/ sau /info), fara prefix (Curs 1, slide 23-24)
    def pagina(self):
        # "http://127.0.0.1:8000/tenis_masa/info" -> ["http://127.0.0.1:8000", "/info"]
        parti = self.url.split("/tenis_masa")
        return parti[1]

    # L1T1C7, L1T1C10: data accesarii, ca HTML pentru /info, dupa parametrul data (zi, timp sau lipsa)
    def calculeaza_data(self, tip="", format="%A, %d %B %Y, %H:%M:%S"):
        if tip == "zi":
            format = "%A, %d %B %Y"
        elif tip == "timp":
            format = "%H:%M:%S"
        text = data_romana(self.data, format)
        return "<section><h2>Data si ora</h2><p>" + text + "</p></section>"

    # L1T1C9: textul afisat in consola la fiecare accesare (__str__, Curs 3, slide 39-41)
    def __str__(self):
        text = "id: " + str(self.id) + "\n"
        text += "ip_client: " + str(self.ip_client) + "\n"
        text += "string_url: " + self.string_url() + "\n"
        text += "pagina: " + self.pagina() + "\n"
        text += "calculeaza_data: " + self.calculeaza_data() + "\n"
        text += "lista_parametri: " + str(self.lista_parametri()) + "\n"
        return text


# L2, L5: True daca textul are doar cifre 0-9 (isdigit accepta si alte cifre Unicode)
def doar_cifre(text):
    if text == "":
        return False
    for i in range(len(text)):
        if text[i] < "0" or text[i] > "9":
            return False
    return True


# L1T1C2, L2T2C3: pagina principala (Curs 1, slide 23; render, Curs 2, slide 13)
def index(request):
    if request.user.has_perm("tenis_masa.change_produs"):
        messages.success(request, "Ai permisiunea de la grup.")
    if request.user.has_perm("tenis_masa.add_produs"):
        messages.success(request, "Ai permisiunea proprie.")
    return render(request, "tenis_masa/index.html")



# L1T1C2, L1T1C3, L1T1C7, L1T1C10, L2T2C7: pagina /info, cu parametrul ?data=zi sau ?data=timp
# (request.GET.get, Curs 1, slide 26; request.accesare, Curs 1, slide 33; render, Curs 2, slide 13)
def info(request):
    tip = request.GET.get("data", "")  # "" daca lipseste ?data=
    sectiune_data = request.accesare.calculeaza_data(tip)
    return render(request, "tenis_masa/info.html", {"sectiune_data": sectiune_data})


# L2T1C4: proprietatile accesarii, coloanele posibile ale tabelului din /log
PROPRIETATI_ACCESARE = ["id", "ip_client", "url", "parametri", "data"]


# L2T1C2, L2T1C5: accesarea cu id-ul dat, sau None
def cauta_accesare(id):
    for i in range(len(accesari)):
        if accesari[i].id == id:
            return accesari[i]
    return None


# L2T1C4: valoarea unei proprietati, ca text pentru tabel
def valoare_proprietate(accesare, proprietate):
    if proprietate == "id":
        return str(accesare.id)
    if proprietate == "ip_client":
        return accesare.ip_client
    if proprietate == "url":
        return accesare.url
    if proprietate == "parametri":
        return str(accesare.parametri)
    if proprietate == "data":
        return data_romana(accesare.data, "%A, %d %B %Y, %H:%M:%S")
    return ""


# L2T1C1, L2T1C2, L2T1C3, L2T1C4, L2T1C5: pagina /log (GET.get si getlist, Curs 1, slide 26 si 29-30)
def log(request):
    erori = []

    # L5T1: mesaj informativ cand lipsesc parametrii (Curs 5, slide 5)
    if len(request.GET) == 0:
        messages.info(request, "Poti folosi parametrii ultimele, accesari (nr sau detalii), iduri, dubluri si tabel.")

    # L2T1C1: toate accesarile sau, cu ?ultimele=n, ultimele n
    lista = accesari
    eroare_ultimele = None
    ultimele = request.GET.get("ultimele")
    if ultimele is not None:
        try:
            n = int(ultimele)
            if n < 0:
                erori.append("Parametrul ultimele nu poate fi negativ.")
            elif n > len(accesari):
                # toate accesarile, apoi mesajul de eroare
                eroare_ultimele = "Exista doar " + str(len(accesari)) + " accesari fata de " + str(n) + " accesari cerute"
            else:
                lista = []
                for i in range(len(accesari) - n, len(accesari)):
                    lista.append(accesari[i])
        except ValueError:
            erori.append("Parametrul ultimele trebuie sa fie un numar intreg.")

    # L2T1C2: ?iduri=2,3&iduri=5 - accesarile cu id-urile date, in ordine;
    # un id repetat apare o singura data, cu exceptia ?dubluri=true
    valori_iduri = request.GET.getlist("iduri")
    if len(valori_iduri) > 0:
        dubluri = request.GET.get("dubluri", "false").lower() == "true"
        iduri = []
        for i in range(len(valori_iduri)):
            bucati = valori_iduri[i].split(",")
            for j in range(len(bucati)):
                text = bucati[j].strip()
                if text == "":
                    continue
                if not doar_cifre(text):
                    erori.append("„" + text + "” nu este un id valid.")
                    continue
                numar = int(text)
                if dubluri or numar not in iduri:
                    iduri.append(numar)
        lista = []
        for i in range(len(iduri)):
            acc = cauta_accesare(iduri[i])
            if acc is None:
                erori.append("Nu exista accesarea cu id-ul " + str(iduri[i]) + ".")
            else:
                lista.append(acc)

    # L2T1C2: ?accesari=nr - numarul de accesari
    # L2T1C3: ?accesari=detalii - data si ora fiecarei accesari
    param_accesari = request.GET.get("accesari")
    numar_accesari = None
    detalii_accesari = None
    if param_accesari == "nr":
        numar_accesari = len(accesari)
    elif param_accesari == "detalii":
        detalii_accesari = []
        for i in range(len(accesari)):
            detalii_accesari.append(data_romana(accesari[i].data, "%A, %d %B %Y, %H:%M:%S"))
    elif param_accesari is not None:
        erori.append("Parametrul accesari poate avea doar valorile „nr” sau „detalii”.")

    # L2T1C3: sectiunea "Parametri" (numarul si numele parametrilor)
    nume_parametri = []
    chei = list(request.GET.keys())
    for i in range(len(chei)):
        nume_parametri.append(chei[i])

    # L2T1C4: ?tabel=tot sau ?tabel=id,url
    coloane_tabel = None
    randuri_tabel = None
    param_tabel = request.GET.get("tabel")
    if param_tabel is not None:
        coloane_tabel = []
        if param_tabel == "tot":
            for i in range(len(PROPRIETATI_ACCESARE)):
                coloane_tabel.append(PROPRIETATI_ACCESARE[i])
        else:
            bucati = param_tabel.split(",")
            for i in range(len(bucati)):
                nume = bucati[i].strip()
                if nume in PROPRIETATI_ACCESARE:
                    coloane_tabel.append(nume)
                elif nume != "":
                    erori.append("Accesarile nu au proprietatea „" + nume + "”.")
        randuri_tabel = []
        for i in range(len(lista)):
            rand = []
            for j in range(len(coloane_tabel)):
                rand.append(valoare_proprietate(lista[i], coloane_tabel[j]))
            randuri_tabel.append(rand)

    # L2T1C5: pagina cea mai putin si cea mai mult accesata
    pagini = []
    nr_accesari_pagina = []
    for i in range(len(accesari)):
        pagina = accesari[i].pagina()
        gasit = False
        for j in range(len(pagini)):
            if pagini[j] == pagina:
                nr_accesari_pagina[j] = nr_accesari_pagina[j] + 1
                gasit = True
        if not gasit:
            pagini.append(pagina)
            nr_accesari_pagina.append(1)
    pagina_min = None
    pagina_max = None
    if len(pagini) > 0:
        imin = 0
        imax = 0
        for j in range(1, len(pagini)):
            if nr_accesari_pagina[j] < nr_accesari_pagina[imin]:
                imin = j
            if nr_accesari_pagina[j] > nr_accesari_pagina[imax]:
                imax = j
        pagina_min = pagini[imin] + " (" + str(nr_accesari_pagina[imin]) + " accesari)"
        pagina_max = pagini[imax] + " (" + str(nr_accesari_pagina[imax]) + " accesari)"

    # randarea (Curs 2, slide 13)
    return render(request, "tenis_masa/log.html", {
        "lista": lista,
        "erori": erori,
        "eroare_ultimele": eroare_ultimele,
        "numar_accesari": numar_accesari,
        "detalii_accesari": detalii_accesari,
        "nume_parametri": nume_parametri,
        "coloane_tabel": coloane_tabel,
        "randuri_tabel": randuri_tabel,
        "pagina_min": pagina_min,
        "pagina_max": pagina_max,
    })


# L2T1C5: pagina /accesare[id]; id-ul vine din expresia regulata, ca text (Curs 2, slide 7)
def accesare(request, id):
    acc = cauta_accesare(int(id))
    return render(request, "tenis_masa/accesare.html", {"acc": acc, "id": id})


# L2T1C5, L2T2C1, L2T2C8: pagina /despre (Curs 2, slide 13)
def despre(request):
    return render(request, "tenis_masa/despre.html")


# L2T1C5: pagina /istoric (Curs 2, slide 13)
def istoric(request):
    return render(request, "tenis_masa/istoric.html")


# L2T2C9, L2T2C10: paginile neterminate din meniu (Curs 1, slide 25; Curs 2, slide 13)
def in_lucru(request):
    return render(request, "tenis_masa/in_lucru.html")


# Exemplul de paginare din Curs 4, slide 29, pe Ambalaj, cu 5 elemente pe pagina (pagina /ambalaje)
def afisare_produse(request):
    nrPagina=request.GET.get("pagina")
    produse=Ambalaj.objects.all()
    paginator = Paginator(produse, 5)
    mesajEroare=None
    try:
        obPagina = paginator.page(nrPagina)
    # pagina lipsa sau care nu e numar -> prima pagina
    except PageNotAnInteger:
        obPagina = paginator.page(1)
    except EmptyPage:
        obPagina=None
        mesajEroare = "Nu mai sunt produse"
    return render(request, 'tenis_masa/ambalaje.html',
                    {
                        'pagina': obPagina,
                        'eroare': mesajEroare
                    }
    )


# L4T3C3: coloanele dupa care se pot sorta produsele
COLOANE_SORTARE = ["nume", "pret", "stoc", "greutate", "data_adaugare"]


# L4T3C5, L4T3C6, L5T2C3: query string-ul curent fara parametrii din de_scos (si fara un tag dat),
# ca linkurile sa pastreze ceilalti parametri (getlist, Curs 1, slide 29)
def parametri_url(request, de_scos, tag_de_scos=None):
    perechi = []
    chei = list(request.GET.keys())
    for i in range(len(chei)):
        nume = chei[i]
        if nume in de_scos:
            continue
        valori = request.GET.getlist(nume)
        for j in range(len(valori)):
            if nume == "tag" and valori[j] == tag_de_scos:
                continue
            perechi.append((nume, valori[j]))
    return urlencode(perechi)


# L4T3C10: o singura functie pentru pagina cu toate produsele si paginile categoriilor (refolosirea codului).
# L5T2: aplica si formularul de filtrare.
def afiseaza_produse(request, produse, categorie):
    # L5T2C1, L5T2C10: formularul, din parametrii url-ului; ce lipseste ia valoarea implicita (toate produsele)
    date_formular = request.GET.copy()
    if date_formular.get("produse_pe_pagina", "") == "":
        date_formular["produse_pe_pagina"] = str(settings.PROD_PER_PAG)
    if date_formular.get("coloane", "") == "":
        date_formular["coloane"] = "3"
    # L5T2C9: pe pagina unei categorii, campul ascuns primeste categoria paginii
    if categorie is not None and date_formular.get("categorie", "") == "":
        date_formular["categorie"] = str(categorie.id)
    # formularul cu datele cererii (Curs 5, slide 11)
    form = FiltruProduseForm(date_formular, categorie_pagina=categorie)

    # L5T2C9: categoria schimbata: eroare (Curs 5, slide 5) si formularul refacut cu categoria corecta
    if not form.is_valid() and categorie is not None and "categorie" in form.errors:
        messages.error(request, "Pe pagina categoriei „" + categorie.nume + "” nu poti filtra dupa alta categorie. Am pastrat categoria paginii.")
        # L7T4 WARNING: campul ascuns a fost modificat de utilizator (din url sau din developer tools)
        logger.warning("Categorie modificata de utilizator: " + request.get_full_path() + ", ip " + str(request.ip_client))
        date_formular["categorie"] = str(categorie.id)
        form = FiltruProduseForm(date_formular, categorie_pagina=categorie)

    produse_pe_pagina = settings.PROD_PER_PAG
    coloane = 3
    # is_valid si cleaned_data (Curs 5, slide 11-12)
    if form.is_valid():
        date = form.cleaned_data
        # L5T2C1, L5T2C2, L5T2C6: filtrele completate (filter/exclude, Curs 4, slide 21; lookup-uri, Curs 3, slide 35)
        if date["nume"] != "":
            produse = produse.filter(nume__icontains=date["nume"])
        if date["descriere"] != "":
            produse = produse.filter(descriere__icontains=date["descriere"])
        if date["pret_min"] is not None:
            produse = produse.filter(pret__gte=date["pret_min"])
        if date["pret_max"] is not None:
            produse = produse.filter(pret__lte=date["pret_max"])
        if date["stoc_min"] is not None:
            produse = produse.filter(stoc__gte=date["stoc_min"])
        if date["nivel_jucator"] != "":
            produse = produse.filter(nivel_jucator=date["nivel_jucator"])
        if date["greutate_max"] is not None:
            produse = produse.filter(greutate__lte=date["greutate_max"])
        if date["adaugat_dupa"] is not None:
            produse = produse.filter(data_adaugare__date__gte=date["adaugat_dupa"])
        if date["cu_imagine"]:
            produse = produse.exclude(imagine="").exclude(imagine__isnull=True)
        if date["contine_tagul"] != "":
            produse = produse.filter(taguri__contains=[date["contine_tagul"]])
        if date["categorie"] is not None:
            produse = produse.filter(categorie=date["categorie"])
        if date["brand"] is not None:
            produse = produse.filter(brand=date["brand"])
        if date["ambalaj"] is not None:
            produse = produse.filter(ambalaj=date["ambalaj"])
        # L5T2C7, L5T2C8: produse pe pagina si numarul de coloane
        if date["produse_pe_pagina"] != "":
            produse_pe_pagina = int(date["produse_pe_pagina"])
        if date["coloane"] != "":
            coloane = int(date["coloane"])
        # L5T2C7: avertisment la schimbarea numarului de produse pe pagina (Curs 5, slide 5)
        anterior = request.GET.get("pe_pagina_anterior", "")
        if anterior != "" and anterior != str(produse_pe_pagina):
            messages.warning(request, "Ai schimbat numarul de produse pe pagina: dupa repaginare e posibil sa fi sarit peste unele produse sau sa le vezi din nou pe cele deja vazute.")
    else:
        # L5T1: eroare cand filtrele nu sunt valide (Curs 5, slide 5)
        messages.error(request, "Filtrele au erori, asa ca nu le-am aplicat. Corecteaza campurile marcate cu rosu.")

    # L4T3C4, L4T3C5: tagurile active, ?tag=a&tag=b (getlist, Curs 1, slide 29);
    # raman produsele care au toate tagurile
    taguri_active = []
    valori_tag = request.GET.getlist("tag")
    for i in range(len(valori_tag)):
        if valori_tag[i] != "" and valori_tag[i] not in taguri_active:
            taguri_active.append(valori_tag[i])
    for i in range(len(taguri_active)):
        produse = produse.filter(taguri__contains=[taguri_active[i]])
    # L4T3C5: linkul "x" al fiecarui tag activ = url-ul curent fara acel tag
    butoane_taguri = []
    for i in range(len(taguri_active)):
        butoane_taguri.append({
            "tag": taguri_active[i],
            "link": "?" + parametri_url(request, ["pagina", "pe_pagina_anterior"], taguri_active[i]),
        })
    # L5T1: mesaj cu tagurile active (Curs 5, slide 5)
    if len(taguri_active) > 0:
        text = ""
        for i in range(len(taguri_active)):
            if i > 0:
                text = text + ", "
            text = text + taguri_active[i]
        messages.info(request, "Vezi doar produsele care au toate tagurile: " + text + ".")

    # L4T3C3: sortarea, ?coloana=pret&sort=a sau sort=d (order_by, Curs 4, slide 22)
    coloana = request.GET.get("coloana", "")
    sort = request.GET.get("sort", "")
    if coloana == "" and sort != "":
        coloana = "nume"
    if coloana in COLOANE_SORTARE:
        if sort == "d":
            produse = produse.order_by("-" + coloana, "id")
        else:
            produse = produse.order_by(coloana, "id")

    # L4T3C6: paginarea (Curs 4, slide 29)
    nrPagina=request.GET.get("pagina")
    paginator = Paginator(produse, produse_pe_pagina)
    mesajEroare=None
    try:
        obPagina = paginator.page(nrPagina)
    except PageNotAnInteger:
        obPagina = paginator.page(1)
    except EmptyPage:
        obPagina=None
        mesajEroare = "Nu mai sunt produse"

    # L4T3C6: textul "Se afiseaza produsele intre k si k+n din totalul de x produse"
    text_interval = None
    if obPagina is not None and paginator.count > 0:
        primul = (obPagina.number - 1) * produse_pe_pagina + 1
        ultimul = primul + len(obPagina.object_list) - 1
        text_interval = "Se afiseaza produsele intre " + str(primul) + " si " + str(ultimul) + " din totalul de " + str(paginator.count) + " produse."

    # L5T1, L5T2C2: niciun produs dupa filtrare (Curs 5, slide 5)
    if paginator.count == 0:
        messages.warning(request, "Nu exista produse care sa respecte filtrele alese. Incearca alte filtre sau reseteaza-le.")
    # L5T1: mesaj de debug cu rezultatul cautarii (Curs 5, slide 5)
    messages.debug(request, "Cautarea a gasit " + str(paginator.count) + " produse, pe " + str(paginator.num_pages) + " pagini de cate " + str(produse_pe_pagina) + ".")
    # L7T4 DEBUG: parametrii cautarii si rezultatul, pentru verificarea filtrelor si a paginarii
    logger.debug("Cautare " + request.get_full_path() + ": " + str(paginator.count) + " produse gasite")

    # randarea (Curs 2, slide 13; pagina si eroare ca in Curs 4, slide 29)
    return render(request, "tenis_masa/produse.html", {
        "pagina": obPagina,
        "eroare": mesajEroare,
        "form": form,
        "categorie": categorie,
        "coloane": coloane,
        "produse_pe_pagina": produse_pe_pagina,
        "text_interval": text_interval,
        "butoane_taguri": butoane_taguri,
        "taguri_active": taguri_active,
        "coloana": coloana,
        "sort": sort,
        "parametri_fara_pagina": parametri_url(request, ["pagina", "pe_pagina_anterior"]),
        "parametri_fara_sortare": parametri_url(request, ["pagina", "pe_pagina_anterior", "coloana", "sort"]),
        "stoc_min": settings.STOC_MIN,
    })


# L4T3C1: pagina cu toate produsele (Curs 4, slide 19; select_related, Curs 4, slide 28)
def produse(request):
    return afiseaza_produse(request, Produs.objects.all().select_related('categorie', 'brand'), None)


# L4T3C7: pagina unei categorii, cu acelasi template; 404 daca nu exista
# (get si DoesNotExist, Curs 4, slide 27; filter si select_related, Curs 4, slide 21 si 28)
def categorie(request, nume_categorie):
    try:
        cat = Categorie.objects.get(nume=nume_categorie)
    except Categorie.DoesNotExist:
        return render(request, "tenis_masa/eroare.html", {
            "titlu": "Categorie inexistenta",
            "mesaj": "Nu exista nicio categorie cu numele „" + nume_categorie + "”.",
        }, status=404)
    return afiseaza_produse(request, Produs.objects.filter(categorie=cat).select_related('categorie', 'brand'), cat)


# L4T3C2: pagina unui produs; 404 daca nu exista (get si DoesNotExist, Curs 4, slide 27)
def produs(request, id):
    try:
        prod = Produs.objects.get(id=id)
    except Produs.DoesNotExist:
        # L7T4 WARNING: link vechi catre un produs sters sau cineva incearca id-uri la intamplare
        logger.warning("Produs inexistent cerut: id " + str(id) + ", ip " + str(request.ip_client))
        return render(request, "tenis_masa/eroare.html", {
            "titlu": "Produs inexistent",
            "mesaj": "Nu exista niciun produs cu id-ul " + str(id) + ".",
        }, status=404)

    # L4T3C2: K produse aleatoare din aceeasi categorie (order_by('?'), exclude, slicing: Curs 4, slide 19-22)
    similare = Produs.objects.filter(categorie=prod.categorie).exclude(id=prod.id).order_by('?')[:settings.K_PRODUSE_SIMILARE]
    # L7T4 DEBUG: produsele alese aleator, pentru verificarea selectiei
    logger.debug("Produse similare pentru produsul " + str(id) + ": " + str(list(similare)))

    # L5T1: avertisment pentru stoc limitat sau epuizat (Curs 5, slide 5)
    if prod.stoc == 0:
        messages.warning(request, "Produsul nu mai este in stoc momentan.")
    elif prod.stoc < settings.STOC_MIN:
        messages.warning(request, "Grabeste-te: mai sunt doar " + str(prod.stoc) + " bucati in stoc.")

    # randarea (Curs 2, slide 13)
    return render(request, "tenis_masa/produs.html", {
        "prod": prod,
        "similare": similare,
        "stoc_min": settings.STOC_MIN,
    })


# L5T3C5a: folderul Mesaje_nerezolvate, in folderul aplicatiei
FOLDER_MESAJE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Mesaje_nerezolvate")

# L5T3C5a: verifica intr-un try daca folderul exista si il creeaza daca lipseste
def folder_existent(cale):
    try:
        os.listdir(cale)
    except FileNotFoundError:
        os.makedirs(cale)
    return cale


# L5T3C4b, L5T3C4c: mesajul ca HTML: un <p> pe rand, spatii comasate, litera mare dupa . ? ! sau ...
def mesaj_in_html(mesaj):
    # L5T3C4c: litera mare dupa sfarsitul unei fraze
    text = ""
    dupa_terminator = False
    for i in range(len(mesaj)):
        c = mesaj[i]
        if c == "." or c == "?" or c == "!":
            dupa_terminator = True
        elif c.isalpha():
            if dupa_terminator:
                c = c.upper()
            dupa_terminator = False
        elif not c.isspace():
            dupa_terminator = False
        text = text + c
    # L5T3C4b: un paragraf pe rand, spatii comasate
    html = ""
    randuri = text.split("\n")
    for i in range(len(randuri)):
        rand = randuri[i].strip()
        while "  " in rand:
            rand = rand.replace("  ", " ")
        if rand != "":
            html = html + "<p>" + escape(rand) + "</p>"
    return html


# L5T3C4, L5T3C5: salveaza mesajul ca JSON, in folderul departamentului (Curs 5, slide 41)
def salveaza_mesaj(request, date):
    # L5T3C5a: folderul principal si cate un subfolder pe departament
    folder_existent(FOLDER_MESAJE)
    departamente = Departament.objects.all()
    for i in range(len(departamente)):
        folder_existent(os.path.join(FOLDER_MESAJE, departamente[i].nume))
    folder = folder_existent(os.path.join(FOLDER_MESAJE, date["departament"]))

    # L5T3C4d: urgent cand zilele de asteptare sunt exact minimul tipului de mesaj
    tip = TipMesaj.objects.get(nume=date["tip_mesaj"])
    urgent = date["minim_zile_asteptare"] == tip.min_zile_asteptare

    # L5T3C5c: mesaj_<timestamp>[_urgent].json
    timestamp = int(time.time())
    nume_fisier = "mesaj_" + str(timestamp)
    if urgent:
        nume_fisier = nume_fisier + "_urgent"

    # L5T3C1k, L5T3C5b: imaginile, ca nume de fisier (sau null)
    campuri_imagini = ["imagine_1", "imagine_2", "imagine_3"]
    nume_imagini = [None, None, None]
    for i in range(len(campuri_imagini)):
        fisier = date[campuri_imagini[i]]
        if fisier is not None:
            nume_imagini[i] = fisier.name

    # L5T3C4a: varsta in ani si luni, in locul datei nasterii
    ani, luni = calculeaza_varsta(date["data_nasterii"])
    acum = datetime.now()
    # L5T3C5b, L5T3C5d: campurile formularului (fara confirmarea e-mailului), ip-ul, data si ora sosirii
    date_json = {
        "nume": date["nume"],
        "prenume": date["prenume"],
        "cnp": date["cnp"],
        "varsta": str(ani) + " ani si " + str(luni) + " luni",
        "email": date["email"],
        "telefon": date["telefon"],
        "tip_mesaj": date["tip_mesaj"],
        "departament": date["departament"],
        "subiect": date["subiect"],
        "minim_zile_asteptare": date["minim_zile_asteptare"],
        "mesaj": mesaj_in_html(date["mesaj"]),
        "imagine_1": nume_imagini[0],
        "imagine_2": nume_imagini[1],
        "imagine_3": nume_imagini[2],
        "gdpr": date["gdpr"],
        "cod_cerere": date["cod_cerere"],
        "urgent": urgent,
        "ip": request.ip_client,
        "data_sosire": acum.strftime("%Y-%m-%d"),
        "ora_sosire": acum.strftime("%H:%M:%S"),
    }
    # scrierea fisierului (json.dump, Curs 5, slide 41)
    with open(os.path.join(folder, nume_fisier + ".json"), 'w', encoding='utf-8') as f:
        json.dump(date_json, f, indent=4, ensure_ascii=False)
    return nume_fisier + ".json"


# L5T3: pagina de contact (Curs 5, slide 11)
def contact(request):
    if request.method == 'POST':
        # request.FILES contine imaginile (multipart/form-data, Curs 5, slide 8)
        form = ContactForm(request.POST, request.FILES)
        if form.is_valid():
            try:
                nume_fisier = salveaza_mesaj(request, form.cleaned_data)
                # L7T4 INFO: un client a trimis un mesaj
                logger.info("Mesaj de contact salvat: " + nume_fisier + ", departamentul " + form.cleaned_data["departament"])
                # L5T1: mesaj de succes si de debug, afisate si dupa redirect (Curs 5, slide 5 si 7)
                messages.success(request, "Multumim! Mesajul tau a ajuns la departamentul " + form.cleaned_data["departament"] + ".")
                messages.debug(request, "Mesajul a fost salvat in fisierul " + nume_fisier + ".")
                return redirect('contact')
            except OSError as e:
                # L7T4 CRITICAL: mesajele se salveaza doar pe disc; daca nu merge, se pierd toate pana intervine cineva
                logger.critical("Mesajele de contact nu pot fi salvate: " + str(e))
                messages.error(request, "Mesajul nu a putut fi salvat, din cauza unei probleme pe server. Incearca mai tarziu.")
        else:
            # L5T1: mesaj de eroare (Curs 5, slide 5)
            messages.error(request, "Mesajul nu a fost trimis. Corecteaza campurile marcate cu rosu.")
    else:
        # L5T3C1m: codul cererii, in campul ascuns
        form = ContactForm(initial={'cod_cerere': genereaza_cod_cerere()})
        # L5T1: mesaj informativ (Curs 5, slide 5)
        messages.info(request, "Campurile marcate cu * sunt obligatorii. Nu uita sa te semnezi la finalul mesajului.")

    # L5T3C1g: departamentele fiecarui tip de mesaj, pentru contact.js
    departamente_pe_tip = {}
    tipuri = TipMesaj.objects.all()
    for i in range(len(tipuri)):
        lista = []
        departamente = tipuri[i].departamente.all()
        for j in range(len(departamente)):
            lista.append(departamente[j].nume)
        departamente_pe_tip[tipuri[i].nume] = lista
        # L7T4 ERROR: fara departamente (de exemplu, sterse din admin), tipul acesta de mesaj nu mai poate fi trimis
        if len(lista) == 0:
            logger.error("Tipul de mesaj " + tipuri[i].nume + " nu are niciun departament")

    # randarea formularului (Curs 5, slide 11)
    return render(request, 'tenis_masa/contact.html', {
        'form': form,
        'departamente_pe_tip': departamente_pe_tip,
    })


# L5T3C5e: /mesaje?departament=...&an=2026&luna=11&zi=18, luna si zi optionale (json.load, Curs 5, slide 40)
def mesaje(request):
    departament = request.GET.get("departament", "")
    an = request.GET.get("an", "")
    luna = request.GET.get("luna", "")
    zi = request.GET.get("zi", "")
    erori = []
    lista_mesaje = []

    # prefixul datei cautate: "2026", "2026-11" sau "2026-11-18"
    prefix = ""
    if an != "":
        if doar_cifre(an) and len(an) == 4:
            prefix = an
            if luna != "":
                if doar_cifre(luna) and int(luna) >= 1 and int(luna) <= 12:
                    prefix = prefix + "-" + doua_cifre(int(luna))
                    if zi != "":
                        if doar_cifre(zi) and int(zi) >= 1 and int(zi) <= 31:
                            prefix = prefix + "-" + doua_cifre(int(zi))
                        else:
                            erori.append("Ziua trebuie sa fie un numar intre 1 si 31.")
                else:
                    erori.append("Luna trebuie sa fie un numar intre 1 si 12.")
            elif zi != "":
                erori.append("Ca sa alegi ziua, trebuie sa dai si luna.")
        else:
            erori.append("Anul trebuie sa aiba 4 cifre.")
    elif luna != "" or zi != "":
        erori.append("Ca sa alegi luna sau ziua, trebuie sa dai si anul.")

    if departament != "":
        # doar departamentele din tabel (nu alte foldere de pe disc)
        if not Departament.objects.filter(nume=departament).exists():
            erori.append("Departamentul „" + departament + "” nu exista.")
        else:
            # L5T3C5a: folderul departamentului se creeaza daca lipseste
            folder = folder_existent(os.path.join(FOLDER_MESAJE, departament))
            fisiere = os.listdir(folder)
            # cele mai noi mesaje primele (numele incep cu timestamp-ul)
            fisiere.sort(reverse=True)
            for i in range(len(fisiere)):
                if not fisiere[i].endswith(".json"):
                    continue
                try:
                    with open(os.path.join(folder, fisiere[i]), 'r', encoding='utf-8') as f:
                        date_fis = json.load(f)
                except (OSError, ValueError) as e:
                    # fisier sters sau JSON invalid: ignorat
                    # L7T4 ERROR: mesajul unui client nu mai poate fi citit
                    logger.error("Fisierul " + fisiere[i] + " din " + departament + " nu poate fi citit: " + str(e))
                    continue
                if not isinstance(date_fis, dict):
                    continue
                if date_fis.get("data_sosire", "").startswith(prefix):
                    lista_mesaje.append({"fisier": fisiere[i], "date": date_fis})

    # randarea (Curs 2, slide 13)
    return render(request, "tenis_masa/mesaje.html", {
        "departament": departament,
        "erori": erori,
        "lista_mesaje": lista_mesaje,
    })


# L5T4: pagina de adaugare a unui produs (Curs 5, slide 25 si 29)
def adauga_produs(request):
    if request.method == 'POST':
        form = ProdusForm(request.POST)
        if form.is_valid():
            # L5T4C10: commit=False, pentru calculul pretului din campurile in plus (Curs 5, slide 29)
            produs_nou = form.save(commit=False)
            pret_furnizor = form.cleaned_data['pret_furnizor']
            adaos = form.cleaned_data['adaos_comercial']
            produs_nou.pret = round(pret_furnizor * (100 + adaos) / 100, 2)
            produs_nou.save()
            # L7T4 INFO: un produs nou a aparut in magazin
            logger.info("Produs adaugat: " + produs_nou.nume + ", " + str(produs_nou.pret) + " lei")
            # L5T1: mesaj de succes, pastrat dupa redirect (Curs 5, slide 5 si 7)
            messages.success(request, "Produsul „" + produs_nou.nume + "” a fost adaugat, cu pretul de vanzare de " + str(produs_nou.pret) + " lei.")
            return redirect(produs_nou.get_absolute_url())
        else:
            # L5T1: mesaj de eroare (Curs 5, slide 5)
            messages.error(request, "Produsul nu a fost adaugat. Corecteaza erorile din formular.")
    else:
        form = ProdusForm()
    return render(request, 'tenis_masa/adauga_produs.html', {'form': form})


# L8T1: pagina de test /interzis, care raspunde mereu cu eroarea 403, prin template (Curs 8, slide 27)
def interzis(request):
    # L8T1C5: contorul paginilor 403, pastrat in sesiune (request.session, Curs 6, slide 42)
    request.session['nr_403'] = request.session.get('nr_403', 0) + 1
    return HttpResponseForbidden(render(request, 'tenis_masa/403.html', {
        'titlu': "",  # L8T1C2: vid, deci template-ul afiseaza "Eroare 403"
        'mesaj_personalizat': "Pagina /interzis este inchisa pentru toti utilizatorii.",  # L8T1C3
        'nr_403': request.session['nr_403'],
        'n_max_403': settings.N_MAX_403,  # L8T1C4
    }))
