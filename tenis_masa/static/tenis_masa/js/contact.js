// L5T3C1: comportamentul paginii de contact
var cnp = document.getElementById("id_cnp");
var tip = document.getElementById("id_tip_mesaj");
var departament = document.getElementById("id_departament");
var departamentePeTip = JSON.parse(document.getElementById("departamente-pe-tip").textContent);
var imagini = [document.getElementById("id_imagine_1"), document.getElementById("id_imagine_2"), document.getElementById("id_imagine_3")];
var gdpr = document.getElementById("id_gdpr");

function actualizeaza() {
    // L5T3C1b: cate cifre au fost scrise in CNP
    var cifre = 0;
    for (var i = 0; i < cnp.value.length; i++) {
        if (cnp.value[i] >= "0" && cnp.value[i] <= "9") {
            cifre++;
        }
    }
    document.getElementById("contor-cnp").textContent = cifre + " cifre";

    // L5T3C1g: departamentele care pot primi tipul ales de mesaj
    var ales = departament.value;
    departament.innerHTML = '<option value="neselectat">neselectat</option>';
    var lista = departamentePeTip[tip.value] || [];
    for (var i = 0; i < lista.length; i++) {
        departament.add(new Option(lista[i], lista[i], false, lista[i] === ales));
    }

    // L5T3C1k: campurile de imagine apar pe rand, apoi mesajul de maxim
    document.getElementById("camp-imagine-2").hidden = imagini[0].files.length === 0;
    document.getElementById("camp-imagine-3").hidden = imagini[1].files.length === 0 || imagini[0].files.length === 0;
    document.getElementById("mesaj-imagini").hidden = imagini[2].files.length === 0;

    // L5T3C1l: butonul de trimitere e blocat cat timp acordul GDPR nu e bifat
    document.getElementById("buton-trimite").disabled = !gdpr.checked;
}

document.getElementById("form-contact").addEventListener("input", actualizeaza);
document.getElementById("form-contact").addEventListener("change", actualizeaza);
// L5T3C1n: starea paginii se reface dupa resetare
document.getElementById("form-contact").addEventListener("reset", function () { setTimeout(actualizeaza, 0); });
actualizeaza();
