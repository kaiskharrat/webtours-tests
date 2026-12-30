"""Page objects de Web Tours.

L'application est faite de cadres imbriques :
index.htm -> header + body ; body -> navbar (menu) + info (contenu).
"""
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait


class WebTours:
    def __init__(self, driver, base_url, delai=10):
        self.d = driver
        self.base = base_url.rstrip("/")
        self.wait = WebDriverWait(driver, delai)

    # --- navigation -------------------------------------------------------
    def ouvrir(self):
        self.d.get(self.base + "/WebTours/index.htm")

    def ouvrir_cgi(self, chemin):
        self.d.switch_to.default_content()
        self.d.get(self.base + "/cgi-bin/" + chemin)

    def cadre(self, *noms):
        self.d.switch_to.default_content()
        for nom in noms:
            self.wait.until(EC.frame_to_be_available_and_switch_to_it((By.NAME, nom)))

    def info(self):
        self.cadre("body", "info")

    def menu(self):
        self.cadre("body", "navbar")

    def texte(self):
        return self.d.find_element(By.TAG_NAME, "body").text

    def attendre_texte(self, *textes):
        """Attend un des textes dans le cadre info et renvoie le contenu."""
        def present(_):
            self.info()
            contenu = self.texte()
            return contenu if any(t in contenu for t in textes) else False
        return self.wait.until(present, "Texte absent : " + " | ".join(textes))

    def saisir(self, nom, valeur):
        champ = self.wait.until(EC.presence_of_element_located((By.NAME, nom)))
        champ.clear()
        champ.send_keys(str(valeur))

    def cliquer(self, nom):
        self.wait.until(EC.element_to_be_clickable((By.NAME, nom))).click()

    def cliquer_menu(self, alt):
        self.menu()
        self.wait.until(
            EC.element_to_be_clickable((By.XPATH, "//img[@alt='%s']" % alt))).click()

    # --- connexion --------------------------------------------------------
    def connecter(self, utilisateur, mot_de_passe):
        self.ouvrir()
        self.menu()
        self.saisir("username", utilisateur)
        self.saisir("password", mot_de_passe)
        self.cliquer("login")

    def deconnecter(self):
        self.cliquer_menu("SignOff Button")
        self.attendre_texte("Welcome to the Web Tours site")

    # --- inscription ------------------------------------------------------
    def inscrire(self, utilisateur, mot_de_passe, confirmation=None,
                 prenom="Test", nom="Auto"):
        self.ouvrir()
        self.info()
        self.d.find_element(By.PARTIAL_LINK_TEXT, "sign up now").click()
        self.attendre_texte("Customer Profile")
        self.saisir("username", utilisateur)
        self.saisir("password", mot_de_passe)
        self.saisir("passwordConfirm",
                    mot_de_passe if confirmation is None else confirmation)
        self.saisir("firstName", prenom)
        self.saisir("lastName", nom)
        self.saisir("address1", "1 rue du Test")
        self.saisir("address2", "Sfax 3000")
        self.cliquer("register")
        return self.attendre_texte("Thank you", "Your username", "Your password")

    # --- recherche --------------------------------------------------------
    def ouvrir_recherche(self):
        self.cliquer_menu("Search Flights Button")
        self.attendre_texte("Departure City")

    def rechercher(self, depart="Denver", arrivee="London", date_depart=None,
                   date_retour=None, passagers=1, classe="Coach",
                   aller_retour=False):
        self.ouvrir_recherche()
        self.remplir_recherche(depart, arrivee, date_depart, date_retour,
                               passagers, classe, aller_retour)
        return self.resultat_recherche()

    def remplir_recherche(self, depart, arrivee, date_depart, date_retour,
                          passagers, classe, aller_retour):
        Select(self.d.find_element(By.NAME, "depart")).select_by_visible_text(depart)
        Select(self.d.find_element(By.NAME, "arrive")).select_by_visible_text(arrivee)
        if date_depart:
            self.saisir("departDate", date_depart)
        if date_retour:
            self.saisir("returnDate", date_retour)
        self.saisir("numPassengers", passagers)
        self.d.find_element(
            By.CSS_SELECTOR, "input[name=seatType][value=%s]" % classe).click()
        if aller_retour:
            self.d.find_element(By.NAME, "roundtrip").click()
        self.cliquer("findFlights")

    def resultat_recherche(self):
        """Attend la fin du formulaire de recherche et renvoie le contenu."""
        def suite(_):
            self.info()
            return not self.d.find_elements(By.NAME, "findFlights") \
                and "Find Flight" in self.texte()
        self.wait.until(suite)
        return self.texte()

    def vols(self, sens="outboundFlight"):
        """Liste des vols proposes : [(numero, prix, date)]."""
        self.info()
        lignes = [e.get_attribute("value").split(";")
                  for e in self.d.find_elements(By.NAME, sens)]
        return [(num, int(prix), date) for num, prix, date in lignes]

    # --- paiement ---------------------------------------------------------
    def choisir_vol(self):
        self.cliquer("reserveFlights")
        return self.attendre_texte("Payment Details")

    def payer(self, carte="4111111111111111", expiration="12/30"):
        self.info()
        self.saisir("creditCard", carte)
        self.saisir("expDate", expiration)
        self.cliquer("buyFlights")
        return self.attendre_texte("Invoice")

    def reserver(self, **recherche):
        self.rechercher(**recherche)
        self.choisir_vol()
        return self.payer()

    # --- itineraire -------------------------------------------------------
    def itineraire(self):
        self.cliquer_menu("Itinerary Button")
        return self.attendre_texte("scheduled flights", "No flights")
