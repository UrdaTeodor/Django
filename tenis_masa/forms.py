# L5: formularele aplicatiei (Curs 5, slide 9).
# re: expresii regulate (Curs 2, slide 3-5); random si date: codul cererii si varsta.
import re
import random
from datetime import date

# forms si ValidationError (Curs 5, slide 9-10 si 22)
from django import forms
from django.core.exceptions import ValidationError
# L5T2C7: PROD_PER_PAG din settings.py (Curs 3, slide 23)
from django.conf import settings

# modelele folosite in formulare (Curs 5, slide 24)
from .models import Produs, Categorie, Brand, Ambalaj, TipMesaj, Departament


# Functii ajutatoare, folosite si in views.py

# L5T3C2a, L5T3C4a: varsta in ani si luni impliniti
def calculeaza_varsta(data_nasterii):
    azi = date.today()
    ani = azi.year - data_nasterii.year
    luni = azi.month - data_nasterii.month
    if azi.day < data_nasterii.day:
        # luna curenta inca nu s-a implinit
        luni = luni - 1
    if luni < 0:
        ani = ani - 1
        luni = luni + 12
    return ani, luni


# L5T3C2d, L5T3C3d: data nasterii din CNP (cifrele 2-7), sau None daca nu e valida.
# Prima cifra da secolul: 1, 2 -> 1900; 5, 6 -> 2000.
def data_din_cnp(cnp):
    if cnp[0] == "1" or cnp[0] == "2":
        secol = 1900
    else:
        secol = 2000
    an = secol + int(cnp[1:3])
    luna = int(cnp[3:5])
    zi = int(cnp[5:7])
    try:
        return date(an, luna, zi)
    except ValueError:
        return None


# L5T3C1m: codul cererii: 3 cifre, 3 litere mici si o cifra de control, ex. 472-kpz-9.
# Cifra de control = (suma cifrelor + pozitiile literelor in alfabet, a=0) % 10.
def genereaza_cod_cerere():
    cod = ""
    suma = 0
    for i in range(3):
        cifra = random.randint(0, 9)
        suma = suma + cifra
        cod = cod + str(cifra)
    cod = cod + "-"
    for i in range(3):
        pozitie = random.randint(0, 25)
        suma = suma + pozitie
        cod = cod + chr(ord('a') + pozitie)
    cod = cod + "-" + str(suma % 10)
    return cod


# L5T3C2i: verifica daca un cod putea fi generat de algoritmul de mai sus
def cod_cerere_valid(cod):
    if len(cod) != 9 or cod[3] != "-" or cod[7] != "-":
        return False
    suma = 0
    for i in range(0, 3):
        if cod[i] < "0" or cod[i] > "9":
            return False
        suma = suma + int(cod[i])
    for i in range(4, 7):
        if cod[i] < "a" or cod[i] > "z":
            return False
        suma = suma + (ord(cod[i]) - ord('a'))
    if cod[8] < "0" or cod[8] > "9":
        return False
    return int(cod[8]) == suma % 10


# L5T3C2b: cuvintele unui text, adica secventele de litere si cifre (re.findall, Curs 2, slide 5)
def cuvinte_din_text(text):
    return re.findall(r'[^\W_]+', text)


# Validatoare externe, refolosite la mai multe campuri (Curs 5, slide 22)

# L5T3C2f: incepe cu litera mare si are doar litere, spatii si cratime (Curs 5, slide 22)
def valideaza_majuscula_si_litere(valoare):
    if not valoare[0].isupper():
        raise ValidationError("Textul trebuie sa inceapa cu litera mare.")
    for i in range(len(valoare)):
        c = valoare[i]
        if not (c.isalpha() or c == " " or c == "-"):
            raise ValidationError("Textul poate contine doar litere, spatii si cratime.")


# L5T3C2g: dupa spatiu sau cratima urmeaza litera mare (Curs 5, slide 22)
def valideaza_majuscula_dupa_separator(valoare):
    for i in range(len(valoare) - 1):
        if valoare[i] == " " or valoare[i] == "-":
            if not valoare[i + 1].isupper():
                raise ValidationError("Dupa spatiu sau cratima trebuie sa urmeze o litera mare.")


# L5T3C2b: fara linkuri si fara siruri ca cuv1.cuv2.cuv3 (Curs 5, slide 22)
def valideaza_fara_linkuri(valoare):
    bucati = valoare.split()
    for i in range(len(bucati)):
        bucata = bucati[i].lower()
        if bucata.find("http://") != -1 or bucata.find("https://") != -1:
            raise ValidationError("Textul nu poate contine linkuri (http:// sau https://).")
        parti = bucata.split(".")
        nr_cuvinte = 0
        for j in range(len(parti)):
            if parti[j] != "":
                nr_cuvinte = nr_cuvinte + 1
        if nr_cuvinte > 2:
            raise ValidationError("Nu se accepta mai mult de 2 cuvinte legate prin puncte (de exemplu cuv1.cuv2.cuv3).")


# L5T4C7: validatoarele externe ale formularului de produse (Curs 5, slide 22)
def valideaza_incepe_cu_majuscula(valoare):
    if not valoare[0].isupper():
        raise ValidationError("Textul trebuie sa inceapa cu litera mare.")


def valideaza_fara_simboluri(valoare):
    for i in range(len(valoare)):
        c = valoare[i]
        if not (c.isalnum() or c == " " or c == "-" or c == "."):
            raise ValidationError("Numele produsului poate contine doar litere, cifre, spatii, puncte si cratime.")


# L5T2: formularul de filtrare a produselor (forms.Form, Curs 5, slide 9-10).
# L5T2C1: un filtru pentru fiecare coloana; pretul are minim si maxim.
# L5T2C4: inputuri potrivite tipului de camp, mesaje de eroare proprii (error_messages, Curs 5, slide 18).
class FiltruProduseForm(forms.Form):
    nume = forms.CharField(
        max_length=100,
        required=False,
        label="Numele contine",
        error_messages={'max_length': "Textul cautat in nume e prea lung (maxim 100 de caractere)."}
    )
    descriere = forms.CharField(
        max_length=100,
        required=False,
        label="Descrierea contine",
        error_messages={'max_length': "Textul cautat in descriere e prea lung (maxim 100 de caractere)."}
    )
    pret_min = forms.DecimalField(
        required=False,
        min_value=0,
        max_digits=8,
        decimal_places=2,
        label="Pret minim (lei)",
        error_messages={
            'invalid': "Pretul minim trebuie sa fie un numar.",
            'min_value': "Pretul minim nu poate fi negativ.",
            'max_digits': "Pretul minim are prea multe cifre.",
            'max_decimal_places': "Pretul minim poate avea cel mult 2 zecimale.",
            'max_whole_digits': "Pretul minim poate avea cel mult 6 cifre inainte de virgula."
        }
    )
    pret_max = forms.DecimalField(
        required=False,
        min_value=0,
        max_digits=8,
        decimal_places=2,
        label="Pret maxim (lei)",
        error_messages={
            'invalid': "Pretul maxim trebuie sa fie un numar.",
            'min_value': "Pretul maxim nu poate fi negativ.",
            'max_digits': "Pretul maxim are prea multe cifre.",
            'max_decimal_places': "Pretul maxim poate avea cel mult 2 zecimale.",
            'max_whole_digits': "Pretul maxim poate avea cel mult 6 cifre inainte de virgula."
        }
    )
    stoc_min = forms.IntegerField(
        required=False,
        min_value=0,
        label="Stoc minim (bucati)",
        error_messages={
            'invalid': "Stocul minim trebuie sa fie un numar intreg.",
            'min_value': "Stocul minim nu poate fi negativ."
        }
    )
    nivel_jucator = forms.ChoiceField(
        required=False,
        choices=[('', 'toate nivelurile')] + Produs.NivelJucator.choices,
        label="Nivelul jucatorului",
        error_messages={'invalid_choice': "Nivelul ales nu exista."}
    )
    greutate_max = forms.IntegerField(
        required=False,
        min_value=1,
        label="Greutate maxima (grame)",
        error_messages={
            'invalid': "Greutatea maxima trebuie sa fie un numar intreg.",
            'min_value': "Greutatea maxima trebuie sa fie cel putin 1 gram."
        }
    )
    # L5T2C4: calendar (input de tip date, cu data in format ISO)
    adaugat_dupa = forms.DateField(
        required=False,
        label="Adaugat dupa data",
        widget=forms.DateInput(format='%Y-%m-%d', attrs={'type': 'date'}),
        error_messages={'invalid': "Data nu este valida."}
    )
    cu_imagine = forms.BooleanField(required=False, label="Doar produsele cu imagine")
    contine_tagul = forms.CharField(
        max_length=30,
        required=False,
        label="Are tagul",
        error_messages={'max_length': "Un tag are cel mult 30 de caractere."}
    )
    # L5T2C6, L5T2C9: filtre pe cheile straine (categorie, brand, ambalaj), ca select
    categorie = forms.ModelChoiceField(
        queryset=Categorie.objects.all(),
        required=False,
        empty_label="toate categoriile",
        label="Categorie",
        error_messages={'invalid_choice': "Categoria aleasa nu exista."}
    )
    brand = forms.ModelChoiceField(
        queryset=Brand.objects.all(),
        required=False,
        empty_label="toate brandurile",
        label="Brand",
        error_messages={'invalid_choice': "Brandul ales nu exista."}
    )
    ambalaj = forms.ModelChoiceField(
        queryset=Ambalaj.objects.all(),
        required=False,
        empty_label="orice ambalaj",
        label="Ambalaj",
        error_messages={'invalid_choice': "Ambalajul ales nu exista."}
    )
    # L5T2C7, L5T2C8: produse pe pagina, multipli de 6 (se impart exact la 1, 2 si 3 coloane)
    produse_pe_pagina = forms.ChoiceField(
        required=False,
        choices=[('6', '6'), ('12', '12'), ('18', '18'), ('24', '24')],
        label="Produse pe pagina",
        error_messages={'invalid_choice': "Poti alege doar una dintre valorile din lista."}
    )
    # L5T2C8: numarul de coloane (1, 2 sau 3)
    coloane = forms.ChoiceField(
        required=False,
        choices=[('1', '1 coloana'), ('2', '2 coloane'), ('3', '3 coloane')],
        label="Afisare pe",
        error_messages={'invalid_choice': "Poti afisa produsele doar pe 1, 2 sau 3 coloane."}
    )

    def __init__(self, *args, categorie_pagina=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.categorie_pagina = categorie_pagina
        # L4T3C6: PROD_PER_PAG e mereu printre optiuni, chiar daca e schimbat in settings.py
        implicit = str(settings.PROD_PER_PAG)
        optiuni = list(self.fields['produse_pe_pagina'].choices)
        gasit = False
        for i in range(len(optiuni)):
            if optiuni[i][0] == implicit:
                gasit = True
        if not gasit:
            optiuni.insert(0, (implicit, implicit))
            self.fields['produse_pe_pagina'].choices = optiuni
        # L5T2C9: pe pagina unei categorii, campul categorie e ascuns si readonly (valoarea o pune view-ul)
        if categorie_pagina is not None:
            self.fields['categorie'].widget = forms.HiddenInput(attrs={'readonly': 'readonly'})

    # L5T2C5: numele cautat are doar litere, cifre, spatii si cratime (clean_<camp>, Curs 5, slide 16)
    def clean_nume(self):
        nume = self.cleaned_data.get('nume')
        for i in range(len(nume)):
            c = nume[i]
            if not (c.isalnum() or c == " " or c == "-"):
                raise forms.ValidationError("In nume poti cauta doar litere, cifre, spatii si cratime.")
        return nume

    # L5T2C5: data nu poate fi in viitor (Curs 5, slide 16)
    def clean_adaugat_dupa(self):
        data = self.cleaned_data.get('adaugat_dupa')
        if data is not None and data > date.today():
            raise forms.ValidationError("Data nu poate fi in viitor.")
        return data

    # L5T2C9: pe pagina unei categorii nu se poate trimite alta categorie (Curs 5, slide 16)
    def clean_categorie(self):
        categorie = self.cleaned_data.get('categorie')
        if self.categorie_pagina is not None and categorie is not None:
            if categorie.id != self.categorie_pagina.id:
                raise forms.ValidationError("Categoria nu poate fi schimbata pe pagina unei categorii.")
        return categorie

    # L5T2C5: pretul minim nu poate depasi pretul maxim (clean, Curs 5, slide 17)
    def clean(self):
        cleaned_data = super().clean()
        pret_min = cleaned_data.get("pret_min")
        pret_max = cleaned_data.get("pret_max")
        if pret_min is not None and pret_max is not None and pret_min > pret_max:
            raise forms.ValidationError("Pretul minim nu poate fi mai mare decat pretul maxim.")
        return cleaned_data


# L5T3C1: formularul de contact (forms.Form, Curs 5, slide 9-10; error_messages, Curs 5, slide 18)
class ContactForm(forms.Form):
    # L5T3C1a: nume si prenume (optional, cu text ajutator, Curs 5, slide 20-21)
    nume = forms.CharField(
        max_length=10,
        label="Nume",
        validators=[valideaza_majuscula_si_litere, valideaza_majuscula_dupa_separator],
        error_messages={
            'required': "Numele este obligatoriu.",
            'max_length': "Numele poate avea cel mult 10 caractere."
        }
    )
    prenume = forms.CharField(
        max_length=30,
        required=False,
        label="Prenume",
        help_text="Prenumele pot fi separate prin spatiu sau cratima.",
        validators=[valideaza_majuscula_si_litere, valideaza_majuscula_dupa_separator],
        error_messages={'max_length': "Prenumele poate avea cel mult 30 de caractere."}
    )
    # L5T3C1b: CNP optional, exact 13 caractere (contorul de cifre e in contact.js)
    cnp = forms.CharField(
        min_length=13,
        max_length=13,
        required=False,
        label="CNP",
        error_messages={
            'min_length': "CNP-ul trebuie sa aiba exact 13 caractere.",
            'max_length': "CNP-ul trebuie sa aiba exact 13 caractere."
        }
    )
    # L5T3C1c: data nasterii, obligatorie, cu calendar
    data_nasterii = forms.DateField(
        label="Data nasterii",
        widget=forms.DateInput(format='%Y-%m-%d', attrs={'type': 'date'}),
        error_messages={
            'required': "Data nasterii este obligatorie.",
            'invalid': "Data nasterii nu este valida."
        }
    )
    # L5T3C1d: e-mailul si confirmarea lui (Curs 5, slide 17)
    email = forms.EmailField(
        label="E-mail",
        error_messages={
            'required': "E-mailul este obligatoriu.",
            'invalid': "Introduceti o adresa de email valida."
        }
    )
    confirmare_email = forms.EmailField(
        label="Confirmare e-mail",
        error_messages={
            'required': "Confirmarea e-mailului este obligatorie.",
            'invalid': "Confirmarea nu este o adresa de email valida."
        }
    )
    # L5T3C1e: telefon optional; textul ajutator spune formatul
    telefon = forms.CharField(
        max_length=15,
        required=False,
        label="Telefon",
        help_text="Format: 07xxxxxxxx (fara prefixul tarii) sau +407xxxxxxxx (cu prefix).",
        error_messages={'max_length': "Numarul de telefon e prea lung (maxim 15 caractere)."}
    )
    # L5T3C1f: tipul mesajului: "neselectat" + tipurile din TipMesaj (incarcate in __init__)
    tip_mesaj = forms.ChoiceField(
        label="Tip mesaj",
        initial="neselectat",
        error_messages={
            'required': "Alege tipul mesajului.",
            'invalid_choice': "Tipul de mesaj ales nu exista."
        }
    )
    # L5T3C1g: departamentul, implicit "neselectat"; lista depinde de tipul mesajului (contact.js)
    departament = forms.ChoiceField(
        label="Departament destinatie",
        initial="neselectat",
        error_messages={
            'required': "Alege departamentul.",
            'invalid_choice': "Departamentul ales nu exista."
        }
    )
    # L5T3C1h: subiectul, obligatoriu, maxim 100 de caractere
    subiect = forms.CharField(
        max_length=100,
        label="Subiect",
        validators=[valideaza_majuscula_si_litere, valideaza_fara_linkuri],
        error_messages={
            'required': "Subiectul este obligatoriu.",
            'max_length': "Subiectul poate avea cel mult 100 de caractere."
        }
    )
    # L5T3C1i: minimul de zile de asteptare, cu eticheta din enunt
    minim_zile_asteptare = forms.IntegerField(
        min_value=1,
        max_value=30,
        label="Pentru review-uri/cereri minimul de zile de asteptare trebuie setat de la 4 incolo iar pentru cereri/intrebari de la 2 incolo. Maximul e 30.",
        error_messages={
            'required': "Scrie cate zile poti astepta raspunsul.",
            'invalid': "Numarul de zile trebuie sa fie un numar natural.",
            'min_value': "Numarul de zile trebuie sa fie cel putin 1.",
            'max_value': "Numarul maxim de zile de asteptare este 30."
        }
    )
    # L5T3C1j: mesajul, cu semnatura ceruta in eticheta (Textarea, Curs 5, slide 10)
    mesaj = forms.CharField(
        widget=forms.Textarea,
        label="Mesaj (semneaza-te la final cu numele tau)",
        validators=[valideaza_fara_linkuri],
        error_messages={'required': "Mesajul este obligatoriu."}
    )
    # L5T3C1k: pana la 3 imagini optionale, afisate pe rand (contact.js)
    imagine_1 = forms.ImageField(
        required=False,
        label="Imagine 1",
        error_messages={'invalid_image': "Fisierul 1 nu este o imagine.", 'empty': "Fisierul 1 este gol."}
    )
    imagine_2 = forms.ImageField(
        required=False,
        label="Imagine 2",
        error_messages={'invalid_image': "Fisierul 2 nu este o imagine.", 'empty': "Fisierul 2 este gol."}
    )
    imagine_3 = forms.ImageField(
        required=False,
        label="Imagine 3",
        error_messages={'invalid_image': "Fisierul 3 nu este o imagine.", 'empty': "Fisierul 3 este gol."}
    )
    # L5T3C1l: acordul GDPR, obligatoriu, implicit nebifat
    gdpr = forms.BooleanField(
        label="Sunt de acord cu prelucrarea datelor personale (GDPR)",
        error_messages={'required': "Fara acordul pentru prelucrarea datelor nu putem primi mesajul."}
    )
    # L5T3C1m: codul cererii, camp ascuns (valoarea o pune view-ul)
    cod_cerere = forms.CharField(
        widget=forms.HiddenInput,
        error_messages={'required': "Lipseste codul cererii. Reincarca pagina."}
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # L5T3C1f, L5T3C1g: optiunile din TipMesaj si Departament, citite la fiecare formular nou
        alegeri_tip = [("neselectat", "neselectat")]
        tipuri = TipMesaj.objects.all()
        for i in range(len(tipuri)):
            alegeri_tip.append((tipuri[i].nume, tipuri[i].nume))
        self.fields['tip_mesaj'].choices = alegeri_tip

        alegeri_departament = [("neselectat", "neselectat")]
        departamente = Departament.objects.all()
        for i in range(len(departamente)):
            alegeri_departament.append((departamente[i].nume, departamente[i].nume))
        self.fields['departament'].choices = alegeri_departament

    # L5T3C2a: expeditorul trebuie sa fie major (clean_<camp>, Curs 5, slide 16)
    def clean_data_nasterii(self):
        data = self.cleaned_data.get('data_nasterii')
        ani, luni = calculeaza_varsta(data)
        if ani < 18:
            raise forms.ValidationError("Trebuie sa ai cel putin 18 ani ca sa ne trimiti un mesaj.")
        return data

    # L5T3C2b: intre 5 si 100 de cuvinte, fiecare de cel mult 15 caractere
    def clean_mesaj(self):
        mesaj = self.cleaned_data.get('mesaj')
        cuvinte = cuvinte_din_text(mesaj)
        if len(cuvinte) < 5 or len(cuvinte) > 100:
            raise forms.ValidationError("Mesajul trebuie sa aiba intre 5 si 100 de cuvinte (acum are " + str(len(cuvinte)) + ").")
        for i in range(len(cuvinte)):
            if len(cuvinte[i]) > 15:
                raise forms.ValidationError("Cuvantul „" + cuvinte[i] + "” are mai mult de 15 caractere.")
        return mesaj

    # L5T3C2c: tipul mesajului e selectat si exista in TipMesaj
    def clean_tip_mesaj(self):
        tip = self.cleaned_data.get('tip_mesaj')
        if tip == "neselectat":
            raise forms.ValidationError("Alege tipul mesajului.")
        if not TipMesaj.objects.filter(nume=tip).exists():
            raise forms.ValidationError("Tipul de mesaj ales nu exista.")
        return tip

    # L5T3C2c: departamentul e selectat si exista in Departament
    def clean_departament(self):
        departament = self.cleaned_data.get('departament')
        if departament == "neselectat":
            raise forms.ValidationError("Alege departamentul catre care trimiti mesajul.")
        if not Departament.objects.filter(nume=departament).exists():
            raise forms.ValidationError("Departamentul ales nu exista.")
        return departament

    # L5T3C2d: CNP-ul are doar cifre, incepe cu 1, 2, 5 sau 6 si contine o data valida
    def clean_cnp(self):
        cnp = self.cleaned_data.get('cnp')
        if cnp == "":
            return cnp
        for i in range(len(cnp)):
            if cnp[i] < "0" or cnp[i] > "9":
                raise forms.ValidationError("CNP-ul poate contine doar cifre.")
        if cnp[0] != "1" and cnp[0] != "2" and cnp[0] != "5" and cnp[0] != "6":
            raise forms.ValidationError("CNP-ul trebuie sa inceapa cu 1, 2, 5 sau 6.")
        if data_din_cnp(cnp) is None:
            raise forms.ValidationError("Cifrele 2-7 din CNP nu formeaza o data valida.")
        return cnp

    # L5T3C2e: fara adrese de e-mail temporare (Curs 5, slide 16)
    def clean_email(self):
        email = self.cleaned_data.get('email')
        pozitie = email.find("@")
        domeniu = email[pozitie + 1:].lower()
        if domeniu == "guerillamail.com" or domeniu == "yopmail.com":
            raise forms.ValidationError("Nu se accepta adrese de e-mail temporare (guerillamail.com sau yopmail.com).")
        return email

    # L5T3C2h: acordul GDPR, verificat si pe server
    def clean_gdpr(self):
        acord = self.cleaned_data.get('gdpr')
        if not acord:
            raise forms.ValidationError("Fara acordul pentru prelucrarea datelor nu putem primi mesajul.")
        return acord

    # L5T3C2i: codul cererii trebuie sa fie valid (cod_cerere_valid)
    def clean_cod_cerere(self):
        cod = self.cleaned_data.get('cod_cerere')
        if not cod_cerere_valid(cod):
            raise forms.ValidationError("Codul cererii nu este valid. Reincarca pagina si trimite din nou mesajul.")
        return cod

    # L5T3C3: validari pe mai multe campuri (clean, Curs 5, slide 17); add_error pune fiecare eroare la campul ei
    def clean(self):
        cleaned_data = super().clean()

        # L5T3C3a: e-mailul si confirmarea coincid (Curs 5, slide 17)
        email = cleaned_data.get("email")
        confirm_email = cleaned_data.get("confirmare_email")
        if email and confirm_email and email != confirm_email:
            self.add_error('confirmare_email', "Adresele de email nu coincid.")

        # L5T3C3b: mesajul se termina cu numele expeditorului (semnatura)
        mesaj = cleaned_data.get("mesaj")
        nume = cleaned_data.get("nume")
        if mesaj and nume:
            cuvinte_mesaj = cuvinte_din_text(mesaj)
            cuvinte_nume = cuvinte_din_text(nume)
            k = len(cuvinte_nume)
            semnat = k > 0 and len(cuvinte_mesaj) >= k
            if semnat:
                for i in range(k):
                    if cuvinte_mesaj[len(cuvinte_mesaj) - k + i].lower() != cuvinte_nume[i].lower():
                        semnat = False
            if not semnat:
                self.add_error('mesaj', "Mesajul trebuie sa se termine cu semnatura ta (numele: " + nume + ").")

        # L5T3C3c: zilele de asteptare sunt cel putin minimul tipului de mesaj (get, Curs 4, slide 27)
        tip = cleaned_data.get("tip_mesaj")
        zile = cleaned_data.get("minim_zile_asteptare")
        if tip and zile is not None:
            try:
                tip_db = TipMesaj.objects.get(nume=tip)
                if zile < tip_db.min_zile_asteptare:
                    self.add_error('minim_zile_asteptare', "Pentru mesajele de tip „" + tip + "” minimul de zile de asteptare este " + str(tip_db.min_zile_asteptare) + ".")
            except TipMesaj.DoesNotExist:
                pass

        # L5T3C3d: CNP-ul corespunde cu data nasterii
        cnp = cleaned_data.get("cnp")
        data_nasterii = cleaned_data.get("data_nasterii")
        if cnp and data_nasterii:
            if data_din_cnp(cnp) != data_nasterii:
                self.add_error('cnp', "CNP-ul nu corespunde cu data nasterii.")

        # L5T3C3e: departamentul ales poate primi tipul ales de mesaj (filter cu "__", Curs 4, slide 24)
        departament = cleaned_data.get("departament")
        if tip and departament:
            if not TipMesaj.objects.filter(nume=tip, departamente__nume=departament).exists():
                self.add_error('departament', "Departamentul „" + departament + "” nu primeste mesaje de tipul „" + tip + "”.")

        return cleaned_data


# L5T4C1: formularul de adaugare a produselor, ModelForm pentru Produs (Curs 5, slide 23-24)
class ProdusForm(forms.ModelForm):
    # L5T4C7: numele are doua validatoare externe (Curs 5, slide 22)
    nume = forms.CharField(
        max_length=100,
        label="Numele produsului",
        validators=[valideaza_incepe_cu_majuscula, valideaza_fara_simboluri],
        error_messages={
            'required': "Numele produsului este obligatoriu.",
            'max_length': "Numele poate avea cel mult 100 de caractere."
        }
    )
    # L5T4C7: primul validator, folosit si la descriere
    descriere = forms.CharField(
        widget=forms.Textarea,
        required=False,
        label="Descriere",
        validators=[valideaza_incepe_cu_majuscula]
    )
    # L5T4C3, L5T4C9: campuri in plus, din care se calculeaza pretul, cu text ajutator (Curs 5, slide 33)
    pret_furnizor = forms.DecimalField(
        max_digits=8,
        decimal_places=2,
        label="Pret de achizitie de la furnizor (lei)",
        help_text="Cat ne costa o bucata la furnizor.",
        error_messages={
            'required': "Scrie pretul de achizitie.",
            'invalid': "Pretul de achizitie trebuie sa fie un numar (de exemplu 120.50).",
            'max_digits': "Pretul de achizitie are prea multe cifre.",
            'max_decimal_places': "Pretul de achizitie poate avea cel mult 2 zecimale.",
            'max_whole_digits': "Pretul de achizitie poate avea cel mult 6 cifre inainte de virgula."
        }
    )
    adaos_comercial = forms.IntegerField(
        label="Adaos comercial (%)",
        help_text="Procentul pus peste pretul de achizitie. Pretul de vanzare = pret achizitie + adaos.",
        error_messages={
            'required': "Scrie adaosul comercial.",
            'invalid': "Adaosul trebuie sa fie un numar intreg de procente."
        }
    )

    class Meta:
        model = Produs
        # L5T4C2: o parte din coloanele tabelului si campurile suplimentare (Curs 5, slide 33)
        fields = ['nume', 'descriere', 'categorie', 'brand', 'nivel_jucator', 'stoc', 'greutate', 'taguri',
                  'pret_furnizor', 'adaos_comercial']
        # L5T4C4: etichete proprii (Curs 5, slide 32)
        labels = {
            'categorie': "Categoria produsului",
            'brand': "Producator (brand)",
            'nivel_jucator': "Recomandat pentru nivelul",
            'stoc': "Bucati in stoc",
            'greutate': "Greutate (grame)",
            'taguri': "Taguri",
        }
        # L5T4C8: mesaje de eroare proprii (Curs 5, slide 32)
        error_messages = {
            'categorie': {
                'required': "Alege categoria produsului.",
                'invalid_choice': "Categoria aleasa nu exista."
            },
            'brand': {
                'invalid_choice': "Brandul ales nu exista."
            },
            'nivel_jucator': {
                'required': "Alege nivelul jucatorului.",
                'invalid_choice': "Nivelul ales nu exista."
            },
            'stoc': {
                'required': "Scrie cate bucati sunt in stoc.",
                'invalid': "Stocul trebuie sa fie un numar intreg.",
                'min_value': "Stocul nu poate fi negativ."
            },
            'greutate': {
                'invalid': "Greutatea trebuie sa fie un numar intreg de grame.",
                'min_value': "Greutatea nu poate fi negativa.",
                'max_value': "Greutatea este mult prea mare."
            },
            'taguri': {
                'item_invalid': "Tagul numarul %(nth)s nu este bun: "
            },
        }
        # L5T4C9: texte ajutatoare (restul vin din model)
        help_texts = {
            'categorie': "Categoria in care va aparea produsul pe site.",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # L5T4C8: mesaj propriu pentru un tag prea lung
        self.fields['taguri'].base_field.error_messages['max_length'] = "un tag poate avea cel mult 30 de caractere."
        # textul optiunii goale de la brand
        self.fields['brand'].empty_label = "fara brand"

    # L5T4C5: pretul de achizitie e pozitiv (Curs 5, slide 31)
    def clean_pret_furnizor(self):
        pret = self.cleaned_data.get('pret_furnizor')
        if pret <= 0:
            raise forms.ValidationError("Pretul de achizitie trebuie sa fie pozitiv.")
        return pret

    # L5T4C5: adaosul e intre 0 si 300% (Curs 5, slide 31)
    def clean_adaos_comercial(self):
        adaos = self.cleaned_data.get('adaos_comercial')
        if adaos < 0 or adaos > 300:
            raise forms.ValidationError("Adaosul comercial trebuie sa fie intre 0 si 300%.")
        return adaos

    # L5T4C5: cel mult 1000 de bucati odata (Curs 5, slide 31)
    def clean_stoc(self):
        stoc = self.cleaned_data.get('stoc')
        if stoc is not None and stoc > 1000:
            raise forms.ValidationError("Nu poti adauga mai mult de 1000 de bucati odata.")
        return stoc

    # L5T4C6: pretul final (achizitie + adaos) e cel mult 20000 de lei (clean, Curs 5, slide 31)
    def clean(self):
        cleaned_data = super().clean()
        pret_furnizor = cleaned_data.get("pret_furnizor")
        adaos = cleaned_data.get("adaos_comercial")
        if pret_furnizor is not None and adaos is not None:
            pret_final = pret_furnizor * (100 + adaos) / 100
            if pret_final > 20000:
                raise forms.ValidationError("Pretul final (" + str(round(pret_final, 2)) + " lei) nu poate depasi 20000 de lei. Micsoreaza pretul de achizitie sau adaosul.")
        return cleaned_data
