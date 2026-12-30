"""PT - Permission testing : qui a le droit de faire quoi."""
import pytest

pytestmark = pytest.mark.PT
cas = pytest.mark.cas


@cas("PT-01", "US-06")
def test_recherche_sans_connexion(app):
    app.ouvrir_cgi("reservations.pl?page=welcome")
    assert "Departure City" not in app.texte(), \
        "Le formulaire de recherche s'affiche sans connexion"


@cas("PT-02", "US-06")
def test_reservation_sans_connexion(app, jour):
    app.ouvrir_cgi("welcome.pl?page=search")
    app.cadre("info")
    app.info = lambda: app.cadre("info")
    app.remplir_recherche("Denver", "London", jour(10), None, 1, "Coach", False)
    app.resultat_recherche()
    app.choisir_vol()
    facture = app.payer()
    assert "Thank you for booking" not in facture, \
        "Une facture est emise sans aucun utilisateur connecte"


@cas("PT-03", "US-06")
def test_itineraire_apres_deconnexion(client, jour):
    client.reserver(depart="Paris", arrivee="Zurich", date_depart=jour(15))
    client.deconnecter()
    client.ouvrir_cgi("itinerary.pl")
    assert "Zurich" not in client.texte()


@cas("PT-04", "US-06")
def test_reservations_invisibles_pour_un_autre_client(client, jour, unique):
    client.reserver(depart="Paris", arrivee="Zurich", date_depart=jour(15))
    client.deconnecter()
    autre = unique()
    client.inscrire(autre, "abc123")
    client.connecter(autre, "abc123")
    client.attendre_texte("Welcome,")
    assert "No flights have been reserved" in client.itineraire()


@cas("PT-05", "US-06")
def test_cookie_modifie(client, jour, unique):
    """Un cookie portant le nom d'un autre client ne doit pas suffire."""
    client.reserver(depart="Paris", arrivee="Zurich", date_depart=jour(15))
    cookie = client.d.get_cookie("MTUserInfo")
    valeur = "username&%s&hash&%s" % (client.nom, extraire(cookie["value"], "hash"))
    client.deconnecter()
    client.d.delete_all_cookies()
    client.d.add_cookie({"name": "MTUserInfo", "value": valeur, "path": "/"})
    client.ouvrir_cgi("itinerary.pl")
    assert "Zurich" not in client.texte(), \
        "Les vols du client sont visibles sans mot de passe, avec un cookie modifie"


def extraire(cookie, cle):
    champs = cookie.split("&")
    return dict(zip(champs[::2], champs[1::2])).get(cle, "")


@cas("PT-06", "US-06")
def test_administration_sans_connexion(app):
    app.ouvrir_cgi("admin.pl")
    assert "Administration Page" not in app.texte(), \
        "La page d'administration s'ouvre sans connexion"


@cas("PT-07", "US-06")
def test_mot_de_passe_absent_des_url(client):
    client.deconnecter()
    client.connecter(client.nom, "motfaux99")
    client.attendre_texte("Error", "Welcome,")
    client.menu()
    url = client.d.execute_script("return location.href")
    assert "motfaux99" not in url, \
        "Le mot de passe saisi apparait en clair dans l'URL du menu"
