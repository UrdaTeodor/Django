# L1T1C4, L1T1C9: clasa Accesare si lista accesarilor, din views.py
from .views import Accesare, accesari


# L1T1C8: IP-ul clientului, dupa get_ip din enuntul L1T1
def get_ip(request):
    lista = request.META.get("HTTP_X_FORWARDED_FOR")
    if lista:
        # prin proxy-uri: "ip1, ip2, ip3"; se ia ultimul, ca in enunt
        ip_uri = lista.split(",")
        ultimul = ip_uri[len(ip_uri) - 1]
        return ultimul.strip()  # scoate spatiile de la capete
    return request.META.get("REMOTE_ADDR")


# L1T1C8, L1T1C9: afla IP-ul si creeaza o Accesare la fiecare cerere (Curs 1, slide 32-33).
# L2T2C6: request.ip_client e IP-ul din footer.
class AccesareMiddleware:
    def __init__(self, get_response):  # rulat o singura data, la pornirea serverului
        self.get_response = get_response

    def __call__(self, request):
        ip = get_ip(request)
        # proprietate noua pe request (Curs 1, slide 33)
        request.ip_client = ip

        # doar paginile aplicatiei, fara /admin
        if request.path.startswith("/tenis_masa/"):
            # url-ul fara parametri, parametrii ca dictionar si query string-ul original
            url = request.build_absolute_uri(request.path)  # fara query string
            parametri = request.GET.dict()
            query_string = request.META.get("QUERY_STRING", "")
            accesare = Accesare(ip, url, parametri, query_string)
            # L2T1: accesarea e pastrata pentru pagina /log
            accesari.append(accesare)
            # L1T1C9: textul accesarii in consola (varianta ASCII cand codarea consolei nu permite caracterele)
            try:
                print(accesare)
            except UnicodeEncodeError:
                print(str(accesare).encode("ascii", "replace").decode("ascii"))
            request.accesare = accesare  # ca view-ul sa o gaseasca

        raspuns = self.get_response(request)  # aici ruleaza view-ul
        return raspuns
