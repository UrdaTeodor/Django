from django.db import models
# L4T3C4: ArrayField pentru taguri, doar pe PostgreSQL (Curs 3, slide 44)
from django.contrib.postgres.fields import ArrayField
# L4T3C2: reverse, pentru get_absolute_url
from django.urls import reverse


# L3T1, L2T3C2: categoriile de produse (Curs 3, slide 39-41)
class Categorie(models.Model):
    class Meta:
        # L3T1C4: ordonare implicita (Curs 3, slide 33 si 39)
        ordering = ['ordine_meniu', 'nume']
        # L3T2: numele la singular si plural in admin (Curs 3, slide 33)
        verbose_name = "categorie"
        verbose_name_plural = "categorii"
        # L3T1C10: culoarea incepe cu # (CheckConstraint cu Q, Curs 3, slide 36 si 41)
        constraints = [
            models.CheckConstraint(
                condition=models.Q(culoare__startswith="#"),
                name='culoare_categorie_hex',
                violation_error_message="Culoarea trebuie scrisa in format hex, de exemplu #c0392b."
            )
        ]

    # L3T1C2, L3T1C9: nume unic, cu mesaje de eroare proprii (Curs 3, slide 13-15)
    nume = models.CharField(
        max_length=50,
        unique=True,
        error_messages={
            'unique': "Exista deja o categorie cu acest nume.",
            'max_length': "Numele categoriei este prea lung (maxim 50 de caractere)."
        }
    )
    # L2T3C2: descrierea categoriei (TextField, Curs 3, slide 16).
    descriere = models.TextField()
    # L3T1C6, L3T1C7, L4T3C9: culoarea categoriei, cu default si help_text (Curs 3, slide 12 si 41)
    culoare = models.CharField(
        max_length=7,
        default="#2c3e50",
        help_text="Culoarea categoriei in format hex (de exemplu #c0392b); cu ea se coloreaza chenarele produselor."
    )
    # L3T1C6, L3T1C7, L4T3C9: iconita FontAwesome, cu default si help_text (Curs 3, slide 12 si 41)
    sigla = models.CharField(
        max_length=60,
        default="fa-solid fa-table-tennis-paddle-ball",
        help_text="Clasa unei iconite FontAwesome, de exemplu fa-solid fa-shirt."
    )
    # L2T3C2, L3T1C6, L3T1C7: locul in meniu (atributul in plus), cu default si help_text (Curs 3, slide 12 si 41)
    ordine_meniu = models.PositiveSmallIntegerField(
        default=0,
        help_text="Categoriile cu numarul mai mic apar primele in meniu."
    )

    # L3T2: afisarea in admin (Curs 3, slide 39)
    def __str__(self):
        return self.nume

    # L9T1: url-ul paginii categoriei, folosit in sitemap (Curs 9, slide 20)
    def get_absolute_url(self):
        return reverse('categorie', args=[self.nume])


# L3T1: brandurile; un brand are mai multe produse (Curs 3, slide 39-41)
class Brand(models.Model):
    class Meta:
        # L3T1C4: ordonare implicita dupa nume (Curs 3, slide 33 si 39).
        ordering = ['nume']
        # L3T2: pluralul corect in admin (Curs 3, slide 33).
        verbose_name = "brand"
        verbose_name_plural = "branduri"
        # L3T1C10: anul infiintarii lipseste sau e cel putin 1850 (Curs 3, slide 34-36)
        constraints = [
            models.CheckConstraint(
                condition=models.Q(an_infiintare__isnull=True) | models.Q(an_infiintare__gte=1850),
                name='brand_an_infiintare_valid',
                violation_error_message="Anul infiintarii trebuie sa fie cel putin 1850."
            )
        ]
        # L3T1C11: index pe tara de origine (Curs 3, slide 37-39)
        indexes = [
            models.Index(fields=['tara_origine'], name='brand_tara_idx'),
        ]

    # L3T1C2, L3T1C9: nume unic, cu mesaje de eroare proprii (Curs 3, slide 13-15).
    nume = models.CharField(
        max_length=50,
        unique=True,
        error_messages={
            'unique': "Acest brand exista deja.",
            'max_length': "Numele brandului este prea lung (maxim 50 de caractere)."
        }
    )
    # L3T1: tara de origine a brandului (CharField, Curs 3, slide 16).
    tara_origine = models.CharField(max_length=50)
    # L3T1C1, L3T1C3, L3T1C9: URLField optional, cu mesaj de eroare propriu (Curs 3, slide 12, 14 si 24)
    site_web = models.URLField(
        null=True,
        blank=True,
        error_messages={
            'invalid': "Adresa site-ului nu este valida (trebuie sa inceapa cu http:// sau https://)."
        }
    )
    # L3T1C1, L3T1C7: camp optional, cu text ajutator (Curs 3, slide 12 si 41)
    an_infiintare = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text="Anul in care a fost infiintata firma producatoare."
    )
    # L3T1C12: sigla, ImageField (Curs 3, slide 19-20 si 39)
    logo = models.ImageField(upload_to='branduri/', null=True, blank=True)

    # L3T2: afisarea in admin (Curs 3, slide 39).
    def __str__(self):
        return self.nume


# L3T1: ambalajele; un ambalaj poate fi folosit la mai multe produse (modelul din Curs 3, slide 47)
class Ambalaj(models.Model):
    class Meta:
        # L3T1C10: constrangere cu Q (Curs 3, slide 41)
        constraints = [
            models.CheckConstraint(
                condition=models.Q(nivel_rezistenta__lte=10) & models.Q(nivel_rezistenta__gte=1),
                name='limite_rezista_ambalaj',
                violation_error_message="Nivelul de rezistenta trebuie sa fie intre 1 si 10 inclusiv!"
            )
        ]
        # L3T2: pluralul corect in admin (Curs 3, slide 33)
        verbose_name = "ambalaj"
        verbose_name_plural = "ambalaje"
        # L3T1C4: ordonare implicita dupa nume (Curs 3, slide 33)
        ordering = ['nume']

    # L3T1C5: materialul: plastic, hartie sau carton (choices, Curs 3, slide 29)
    MATERIALE = (
        ('plastic', 'plastic'),
        ('hartie', 'hartie'),
        ('carton', 'carton'),
    )

    nume=models.CharField(max_length=200, unique=True)
    culoare=models.CharField(max_length=100, null=True)
    nivel_rezistenta=models.PositiveIntegerField(
        help_text="Valori intre 1 si 10. Un numar mai mare indica rezistenta mai mare",
        null=True
    )
    descriere = models.TextField(null=True)
    # L3T1C5, L3T1C6: choices cu valoare implicita (Curs 3, slide 29)
    material = models.CharField(max_length=10, choices=MATERIALE, default='carton')

    # L3T2: afisarea in admin (Curs 3, slide 41)
    def __str__(self):
        return f"{self.nume}: {self.culoare}"


# L3T1, L2T3C1: produsele, cu peste 7 atribute (dupa modelul Prajitura, Curs 3, slide 43-44)
class Produs(models.Model):
    # L3T1C5: nivelul jucatorului (TextChoices, Curs 3, slide 29-30)
    class NivelJucator(models.TextChoices):
        INCEPATOR = 'incepator', 'Incepator'
        INTERMEDIAR = 'intermediar', 'Intermediar'
        AVANSAT = 'avansat', 'Avansat'
        PROFESIONIST = 'profesionist', 'Profesionist'

    class Meta:
        # L3T1C4: ordonare implicita dupa nume (Curs 3, slide 33 si 39)
        ordering = ['nume']
        # L3T2: pluralul corect in admin (Curs 3, slide 33).
        verbose_name = "produs"
        verbose_name_plural = "produse"
        # L3T1C10: constrangeri cu models.Q (Curs 3, slide 34-36).
        constraints = [
            # pretul trebuie sa fie strict pozitiv
            models.CheckConstraint(
                condition=models.Q(pret__gt=0),
                name='produs_pret_pozitiv',
                violation_error_message="Pretul trebuie sa fie mai mare decat 0."
            ),
            # greutatea, daca e data, e intre 1 g si 150 kg
            models.CheckConstraint(
                condition=models.Q(greutate__isnull=True) | (models.Q(greutate__gte=1) & models.Q(greutate__lte=150000)),
                name='produs_greutate_valida',
                violation_error_message="Greutatea trebuie sa fie intre 1 si 150000 de grame."
            ),
        ]
        # L3T1C11: indexuri pe campurile de sortare si filtrare (Curs 3, slide 37-39)
        indexes = [
            models.Index(fields=['pret'], name='produs_pret_idx'),
            models.Index(fields=['-data_adaugare'], name='produs_data_idx'),
            models.Index(fields=['nivel_jucator'], name='produs_nivel_idx'),
            # index partial, doar pe produsele in stoc (Curs 3, slide 43)
            models.Index(
                fields=['stoc'],
                name='produse_disponibile_idx',
                condition=models.Q(stoc__gt=0)
            ),
        ]

    # L3T1C2, L3T1C9: nume unic, cu mesaje de eroare proprii (Curs 3, slide 15)
    nume = models.CharField(
        max_length=100,
        unique=True,
        error_messages={
            'unique': "Un produs cu acest nume exista deja in magazin.",
            'blank': "Te rugam sa introduci un nume, nu poate fi gol.",
            'max_length': "Numele este prea lung (maxim 100 de caractere)."
        }
    )
    # L3T1C1: descriere optionala (Curs 3, slide 12)
    descriere = models.TextField(null=True, blank=True)
    # L3T1C9: mesaje de eroare proprii (Curs 3, slide 15)
    pret = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        error_messages={
            "max_digits": "Numarul total de cifre nu poate depasi 8.",
            "max_decimal_places": "Nu pot fi mai mult de 2 zecimale.",
            "invalid": "Introduceti un numar valid (de exemplu: 12.55)."
        }
    )
    # L3T1C6, L3T1C7, L4T3C4: stocul, cu default si help_text (Curs 3, slide 44)
    stoc = models.PositiveIntegerField(
        default=0,
        help_text="Cate bucati sunt in depozit. Sub STOC_MIN (din settings.py) produsul apare cu stoc limitat."
    )
    # L3T1C5, L3T1C6, L3T1C7: choices cu valoare implicita (Curs 3, slide 44)
    nivel_jucator = models.CharField(
        max_length=20,
        choices=NivelJucator.choices,
        default=NivelJucator.INCEPATOR,
        help_text="Pentru ce nivel de joc este recomandat produsul."
    )
    # L3T1C1, L3T1C7: camp optional, cu text ajutator (Curs 3, slide 12 si 44)
    greutate = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text="Greutatea in grame, fara ambalaj (o paleta are in jur de 180 g)."
    )
    # L3T1C8: data adaugarii, completata automat (auto_now_add, Curs 3, slide 18)
    data_adaugare = models.DateTimeField(auto_now_add=True)
    # L3T1C12, L4T3C1: imaginea produsului (Curs 3, slide 19-20 si 44)
    imagine = models.ImageField(upload_to='produse/', null=True, blank=True)
    # L3T1C6, L4T3C4: tagurile, ArrayField cu lista goala implicit (Curs 3, slide 44)
    taguri = ArrayField(
        models.CharField(max_length=30, blank=True),
        default=list,
        blank=True,
        help_text="Cuvinte cheie separate prin virgula, de exemplu: ofensiv,carbon,rapid."
    )
    # L3T1: relatiile one-to-many cu categoria, brandul si ambalajul (ForeignKey, Curs 3, slide 25)
    categorie = models.ForeignKey(Categorie, on_delete=models.PROTECT, related_name="produse")
    brand = models.ForeignKey(Brand, on_delete=models.SET_NULL, null=True, blank=True, related_name="produse")
    ambalaj = models.ForeignKey(Ambalaj, on_delete=models.SET_NULL, null=True, blank=True, related_name="produse")

    # L3T2: afisarea in admin (Curs 3, slide 44)
    def __str__(self):
        return f"{self.nume}"

    # L4T3C2: url-ul paginii produsului
    def get_absolute_url(self):
        return reverse('produs', args=[self.id])


# L2T3C9, L3T1: entitatea slaba, varianta unui produs, identificata prin produs + cod (Curs 3, slide 25 si 36)
class VariantaProdus(models.Model):
    # L3T1C5: culoarea variantei (TextChoices, Curs 3, slide 29)
    class Culoare(models.TextChoices):
        ROSU = 'rosu', 'rosu'
        NEGRU = 'negru', 'negru'
        ALBASTRU = 'albastru', 'albastru'
        VERDE = 'verde', 'verde'
        ROZ = 'roz', 'roz'

    class Meta:
        # L3T1C4: ordonare dupa produs si cod (Curs 3, slide 33)
        ordering = ['produs', 'cod']
        # L3T2: numele in admin (Curs 3, slide 33)
        verbose_name = "varianta de produs"
        verbose_name_plural = "variante de produs"
        constraints = [
            # cheia entitatii slabe: produs + cod (UniqueConstraint, Curs 3, slide 36)
            models.UniqueConstraint(fields=['produs', 'cod'], name='varianta_unica_pe_produs'),
            # L3T1C10: grosimea, daca e data, e intre 1 si 2.5 mm (Curs 3, slide 34-36)
            models.CheckConstraint(
                condition=models.Q(grosime_burete__isnull=True) | (models.Q(grosime_burete__gte=1) & models.Q(grosime_burete__lte=2.5)),
                name='grosime_burete_valida',
                violation_error_message="Grosimea buretelui trebuie sa fie intre 1.0 si 2.5 mm."
            ),
        ]

    # produsul de care depinde varianta (ForeignKey cu CASCADE, Curs 3, slide 25)
    produs = models.ForeignKey(Produs, on_delete=models.CASCADE, related_name="variante")
    # L3T1C7: text ajutator (Curs 3, slide 41)
    cod = models.CharField(
        max_length=20,
        help_text="Codul variantei in cadrul produsului, de exemplu R-2.0 (rosu, burete de 2.0 mm)."
    )
    # L3T1C5, L3T1C6: choices cu valoare implicita (Curs 3, slide 29).
    culoare = models.CharField(max_length=10, choices=Culoare.choices, default=Culoare.NEGRU)
    # L3T1C1, L3T1C7: DecimalField optional, cu text ajutator (Curs 3, slide 12 si 17)
    grosime_burete = models.DecimalField(
        max_digits=3,
        decimal_places=1,
        null=True,
        blank=True,
        help_text="Grosimea buretelui in mm (doar la fetele de paleta)."
    )

    # L3T2: afisarea in admin (Curs 3, slide 39)
    def __str__(self):
        return self.produs.nume + " - " + self.cod


# L3T1, L2T3C5: turneele, in relatie many-to-many cu produsele (Curs 3, slide 28)
class Turneu(models.Model):
    class Meta:
        # L3T1C4: cele mai noi turnee primele (Curs 3, slide 33 si 39)
        ordering = ['-data_inceput']
        # L3T2: pluralul corect in admin (Curs 3, slide 33).
        verbose_name = "turneu"
        verbose_name_plural = "turnee"
        # L3T1C10: premiul nu poate fi negativ (Curs 3, slide 34-36)
        constraints = [
            models.CheckConstraint(
                condition=models.Q(premiu_total__gte=0),
                name='turneu_premiu_nenegativ',
                violation_error_message="Premiul total nu poate fi negativ."
            )
        ]
        # L3T1C11: index pe data (Curs 3, slide 37-39)
        indexes = [
            models.Index(fields=['-data_inceput'], name='turneu_data_idx'),
        ]

    # campurile turneului (CharField si DateField din Curs 3, slide 16 si 18)
    nume = models.CharField(max_length=100)
    oras = models.CharField(max_length=50)
    data_inceput = models.DateField()
    # L3T1C6: valori implicite (Curs 3, slide 12 si 39)
    international = models.BooleanField(default=False)
    premiu_total = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    # L3T1C1, L3T1C3: URLField optional (Curs 3, slide 12 si 24)
    site_web = models.URLField(null=True, blank=True)
    produse = models.ManyToManyField(
        Produs,
        related_name="turnee",
        blank=True,
        help_text="Produsele promovate la acest turneu."
    )

    # L3T2: afisarea in admin (Curs 3, slide 39)
    def __str__(self):
        return self.nume + " (" + self.oras + ")"


# L5T3C1g: departamentele care primesc mesajele de contact (Curs 3, slide 39-41)
class Departament(models.Model):
    class Meta:
        # L3T1C4, L3T2: ordonare si numele in admin (Curs 3, slide 33)
        ordering = ['nume']
        verbose_name = "departament"
        verbose_name_plural = "departamente"

    # nume unic, cu mesaj de eroare propriu (Curs 3, slide 13-15)
    nume = models.CharField(
        max_length=50,
        unique=True,
        error_messages={'unique': "Exista deja un departament cu acest nume."}
    )
    # L3T1C3: un EmailField (Curs 3, slide 24).
    email = models.EmailField(null=True, blank=True)

    # L3T2: afisarea in admin (Curs 3, slide 39)
    def __str__(self):
        return self.nume


# L5T3C1g: tipurile de mesaje, in relatie many-to-many cu departamentele (Curs 3, slide 28)
class TipMesaj(models.Model):
    class Meta:
        # L3T1C4, L3T2: ordinea din enunt (dupa id) si numele in admin (Curs 3, slide 33)
        ordering = ['id']
        verbose_name = "tip de mesaj"
        verbose_name_plural = "tipuri de mesaje"

    # nume unic, cu mesaj de eroare propriu (Curs 3, slide 13-15)
    nume = models.CharField(
        max_length=30,
        unique=True,
        error_messages={'unique': "Exista deja un tip de mesaj cu acest nume."}
    )
    # L5T3C3c: minimul de zile de asteptare al tipului de mesaj (Curs 3, slide 12 si 41)
    min_zile_asteptare = models.PositiveSmallIntegerField(
        default=2,
        help_text="Minimul de zile de asteptare pe care il poate alege utilizatorul pentru acest tip de mesaj."
    )
    # legatura cu departamentele (ManyToManyField, Curs 3, slide 28)
    departamente = models.ManyToManyField(Departament, related_name="tipuri_mesaje")

    # L3T2: afisarea in admin (Curs 3, slide 39)
    def __str__(self):
        return self.nume
