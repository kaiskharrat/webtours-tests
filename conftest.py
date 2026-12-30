import csv
import os
import random
import string
from datetime import date, timedelta
from pathlib import Path

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.service import Service

from pages.webtours import WebTours

BASE_URL = os.environ.get("WEBTOURS_URL", "http://127.0.0.1:1080")
RACINE = Path(__file__).parent
CAPTURES = RACINE / "reports" / "captures"
RESULTATS = []


@pytest.fixture(scope="session")
def navigateur():
    options = webdriver.ChromeOptions()
    if os.environ.get("HEADLESS", "1") == "1":
        options.add_argument("--headless=new")
    options.add_argument("--window-size=1280,800")
    options.add_argument("--no-proxy-server")
    if os.environ.get("CHROME_NO_SANDBOX"):
        options.add_argument("--no-sandbox")
    if os.environ.get("CHROME_BIN"):
        options.binary_location = os.environ["CHROME_BIN"]
    # Sans CHROMEDRIVER, Selenium Manager telecharge le bon pilote.
    pilote = os.environ.get("CHROMEDRIVER")
    driver = webdriver.Chrome(options=options,
                              service=Service(pilote) if pilote else Service())
    yield driver
    driver.quit()


@pytest.fixture
def app(navigateur):
    navigateur.switch_to.default_content()
    navigateur.get(BASE_URL + "/WebTours/index.htm")
    navigateur.delete_all_cookies()
    site = WebTours(navigateur, BASE_URL)
    site.ouvrir()
    return site


def nom_unique(longueur=10):
    alphabet = string.ascii_lowercase + string.digits
    return "t" + "".join(random.choice(alphabet) for _ in range(longueur - 1))


@pytest.fixture
def unique():
    return nom_unique


@pytest.fixture
def client(app):
    """Site ouvert avec un utilisateur neuf, donc sans reservation."""
    app.nom = nom_unique()
    app.inscrire(app.nom, "pass123", prenom="Kais", nom="Kharrat")
    app.connecter(app.nom, "pass123")
    app.attendre_texte("Welcome")
    return app


@pytest.fixture
def jour():
    """jour(10) : date dans 10 jours au format MM/JJ/AAAA."""
    return lambda n: (date.today() + timedelta(days=n)).strftime("%m/%d/%Y")


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    resultat = yield
    rapport = resultat.get_result()
    marque = item.get_closest_marker("cas")
    if marque is None or not (rapport.when == "call" or rapport.failed):
        return
    cas, us = marque.args
    driver = item.funcargs.get("navigateur") or getattr(
        item.funcargs.get("app") or item.funcargs.get("client"), "d", None)
    if driver is not None:
        CAPTURES.mkdir(parents=True, exist_ok=True)
        driver.save_screenshot(str(CAPTURES / (cas + ".png")))
    message = ""
    if rapport.failed:
        message = str(call.excinfo.value).splitlines()[0][:300]
    RESULTATS.append([cas, us, "PASS" if rapport.passed else "FAIL",
                      round(call.duration, 2), message])


def pytest_sessionfinish(session):
    if RESULTATS:
        (RACINE / "reports").mkdir(exist_ok=True)
        with open(RACINE / "reports" / "resultats.csv", "w", newline="",
                  encoding="utf-8-sig") as f:
            w = csv.writer(f, delimiter=";")
            w.writerow(["Cas", "User story", "Resultat", "Duree (s)", "Message"])
            w.writerows(sorted(RESULTATS))
