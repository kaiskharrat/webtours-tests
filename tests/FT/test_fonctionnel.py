"""FT - Functional testing : les parcours normaux."""
import pytest

pytestmark = pytest.mark.FT
cas = pytest.mark.cas


@cas("FT-01", "US-01")
def test_inscription_valide(app, unique):
    nom = unique()
    contenu = app.inscrire(nom, "pass123")
    assert "Thank you, %s" % nom in contenu


@cas("FT-02", "US-02")
def test_connexion_valide(client):
    assert "Welcome, %s" % client.nom in client.texte()


@cas("FT-03", "US-02")
def test_deconnexion(client):
    client.deconnecter()
    client.menu()
    assert client.d.find_elements("name", "username"), \
        "Le formulaire de connexion doit revenir"


@cas("FT-04", "US-03")
def test_recherche_aller_simple(client, jour):
    client.rechercher("Denver", "London", date_depart=jour(10))
    vols = client.vols()
    assert len(vols) == 4
    assert all(prix > 0 and date == jour(10) for _, prix, date in vols)


@cas("FT-05", "US-03")
def test_recherche_aller_retour(client, jour):
    client.rechercher("Paris", "Sydney", jour(10), jour(20), aller_retour=True)
    assert len(client.vols("outboundFlight")) == 4
    assert len(client.vols("returnFlight")) == 4


@cas("FT-06", "US-03")
def test_prix_selon_la_classe(client, jour):
    prix = {}
    for classe in ("Coach", "Business", "First"):
        client.rechercher("Denver", "Paris", jour(10), classe=classe)
        prix[classe] = client.vols()[0][1]
    assert prix["Coach"] < prix["Business"] < prix["First"]


@cas("FT-07", "US-04")
def test_reservation_complete(client, jour):
    client.rechercher("Denver", "London", jour(10))
    prix = client.vols()[0][1]
    client.choisir_vol()
    facture = client.payer()
    assert "Thank you for booking" in facture
    assert "from Denver to London" in facture
    assert "Total Cost $%d" % prix in " ".join(facture.split())


@cas("FT-08", "US-04")
def test_total_pour_deux_passagers(client, jour):
    client.rechercher("Denver", "London", jour(10), passagers=2)
    prix = client.vols()[0][1]
    paiement = client.choisir_vol()
    assert "Total for 2 ticket(s) is = $ %d" % (2 * prix) in paiement


@cas("FT-09", "US-04")
def test_bouton_book_another(client, jour):
    client.reserver(date_depart=jour(10))
    client.cliquer("Book Another")
    assert "Departure City" in client.attendre_texte("Departure City")


@cas("FT-10", "US-05")
def test_reservation_visible_dans_itineraire(client, jour):
    client.reserver(depart="Paris", arrivee="Zurich", date_depart=jour(15))
    contenu = client.itineraire()
    assert "leaves Paris for Zurich" in contenu
    assert jour(15) in contenu
    assert "A total of 1 scheduled flights" in contenu


@cas("FT-11", "US-05")
def test_annuler_une_reservation(client, jour):
    client.reserver(depart="Paris", arrivee="Zurich", date_depart=jour(15))
    client.reserver(depart="Denver", arrivee="London", date_depart=jour(16))
    client.itineraire()
    client.d.find_element("name", "1").click()
    client.cliquer("removeFlights")
    contenu = client.attendre_texte("A total of 1 scheduled", "could not delete")
    assert "leaves Denver for London" in contenu
    assert "Paris" not in contenu


@cas("FT-12", "US-05")
def test_annuler_toutes_les_reservations(client, jour):
    client.reserver(depart="Paris", arrivee="Zurich", date_depart=jour(15))
    client.reserver(depart="Denver", arrivee="London", date_depart=jour(16))
    client.itineraire()
    client.cliquer("removeAllFlights")
    assert "No flights have been reserved" in client.attendre_texte(
        "No flights", "could not delete")


@cas("FT-13", "US-04")
def test_nom_du_client_sur_la_facture(client, jour):
    facture = client.reserver(date_depart=jour(10))
    assert "Kais Kharrat's Flight Invoice" in facture, \
        "Le prenom et le nom sont colles sur la facture"
