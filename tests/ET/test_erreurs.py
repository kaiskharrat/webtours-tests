"""ET - Error testing : l'application doit refuser les saisies invalides."""
import pytest

pytestmark = pytest.mark.ET
cas = pytest.mark.cas


@cas("ET-01", "US-01")
def test_inscription_confirmation_differente(app, unique):
    assert "Your password is invalid" in app.inscrire(unique(), "abc123", "autre")


@cas("ET-02", "US-01")
def test_inscription_nom_avec_caracteres_speciaux(app):
    assert "Your username is invalid" in app.inscrire("kais_k!", "abc123")


@cas("ET-03", "US-01")
def test_inscription_nom_deja_pris(app, unique):
    nom = unique()
    app.inscrire(nom, "abc123")
    assert "Your username is taken" in app.inscrire(nom, "abc123")


@cas("ET-04", "US-01")
def test_inscription_nom_vide(app):
    contenu = app.inscrire("", "abc123")
    assert "Thank you" not in contenu
    assert "taken" not in contenu, \
        "Nom vide : le message dit que le nom est deja pris"


@cas("ET-05", "US-02")
def test_connexion_mauvais_mot_de_passe(client):
    client.deconnecter()
    client.connecter(client.nom, "mauvais")
    assert "Incorrect Password" in client.attendre_texte("Error", "Welcome,")


@cas("ET-06", "US-02")
def test_connexion_utilisateur_inconnu(app, unique):
    app.connecter(unique(), "abc123")
    assert "Incorrect Password" in app.attendre_texte("Error", "Welcome,")


@cas("ET-07", "US-02")
def test_connexion_champs_vides(app):
    app.connecter("", "")
    assert "Incorrect Password" in app.attendre_texte("Error", "Welcome,")


@cas("ET-08", "US-03")
def test_recherche_meme_ville(client, jour):
    client.rechercher("Paris", "Paris", jour(10))
    vols = client.vols()
    assert not vols, "Vol Paris-Paris propose au prix de %d $" % vols[0][1]


@cas("ET-09", "US-03")
def test_recherche_date_passee(client, jour):
    client.rechercher(date_depart="01/01/2020")
    assert not client.vols(), "Des vols sont proposes pour le 01/01/2020"


@cas("ET-10", "US-03")
def test_recherche_retour_avant_depart(client, jour):
    client.rechercher("Denver", "Paris", jour(20), jour(10), aller_retour=True)
    assert not client.vols("returnFlight"), \
        "Le retour est accepte 10 jours avant le depart"


@cas("ET-11", "US-03")
def test_recherche_date_invalide(client):
    contenu = client.rechercher(date_depart="99/99/9999")
    assert contenu.replace("Find Flight", "").strip(), \
        "Date 99/99/9999 : page vide, sans message d'erreur"


@cas("ET-12", "US-03")
def test_recherche_passagers_en_lettres(client, jour):
    client.rechercher(date_depart=jour(10), passagers="abc")
    assert not client.vols(), "Des vols sont proposes pour 'abc' passagers"


@cas("ET-13", "US-04")
def test_paiement_carte_vide(client, jour):
    client.rechercher(date_depart=jour(10))
    client.choisir_vol()
    facture = client.payer(carte="", expiration="")
    assert "Thank you for booking" not in facture, \
        "Reservation confirmee sans numero de carte"


@cas("ET-14", "US-04")
def test_paiement_carte_en_lettres(client, jour):
    client.rechercher(date_depart=jour(10))
    client.choisir_vol()
    facture = client.payer(carte="ABCDEFGH")
    assert "Thank you for booking" not in facture, \
        "Reservation confirmee avec la carte 'ABCDEFGH'"


@cas("ET-15", "US-04")
def test_paiement_carte_expiree(client, jour):
    client.rechercher(date_depart=jour(10))
    client.choisir_vol()
    facture = client.payer(expiration="01/20")
    assert "Thank you for booking" not in facture, \
        "Reservation confirmee avec une carte expiree en 01/20"


@cas("ET-16", "US-05")
def test_annuler_sans_selection(client, jour):
    client.reserver(depart="Paris", arrivee="Zurich", date_depart=jour(15))
    avant = client.itineraire()
    client.cliquer("removeFlights")
    apres = client.attendre_texte("scheduled flights", "No flights", "could not")
    assert apres == avant, "L'itineraire ne doit pas changer"
