"""BT - Boundary testing : valeurs aux limites."""
import pytest

pytestmark = pytest.mark.BT
cas = pytest.mark.cas


def inscrire_puis_connecter(app, nom, mot_de_passe):
    assert "Thank you" in app.inscrire(nom, mot_de_passe)
    app.connecter(nom, mot_de_passe)
    return app.attendre_texte("Error", "Welcome,")


@cas("BT-01", "US-01")
def test_nom_de_14_caracteres(app, unique):
    nom = unique(14)
    assert "Welcome, %s" % nom in inscrire_puis_connecter(app, nom, "abc123")


@cas("BT-02", "US-01")
def test_nom_de_15_caracteres(app, unique):
    contenu = inscrire_puis_connecter(app, unique(15), "abc123")
    assert "Welcome," in contenu, \
        "Compte de 15 caracteres cree, mais connexion impossible"


@cas("BT-03", "US-01")
def test_mot_de_passe_de_15_caracteres(app, unique):
    contenu = inscrire_puis_connecter(app, unique(), "abcdefghijklmno")
    assert "Welcome," in contenu, \
        "Mot de passe de 15 caracteres accepte, mais connexion impossible"


@cas("BT-04", "US-03")
def test_zero_passager(client, jour):
    client.rechercher(date_depart=jour(10), passagers=0)
    assert not client.vols(), "Des vols sont proposes pour 0 passager"


@cas("BT-05", "US-03")
def test_un_passager(client, jour):
    client.rechercher(date_depart=jour(10), passagers=1)
    assert len(client.vols()) == 4


@cas("BT-06", "US-04")
def test_passagers_negatifs(client, jour):
    client.rechercher(date_depart=jour(10), passagers=-1)
    if client.vols():
        paiement = client.choisir_vol()
        total = paiement.split("is = $")[1].split()[0]
        pytest.fail("Total de %s $ pour -1 passager" % total)


@cas("BT-07", "US-03")
def test_depart_aujourdhui(client, jour):
    client.rechercher(date_depart=jour(0))
    assert len(client.vols()) == 4


@cas("BT-08", "US-03")
def test_depart_hier(client, jour):
    client.rechercher(date_depart=jour(-1))
    assert not client.vols(), "Des vols sont proposes pour la date d'hier"
