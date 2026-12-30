# Tests automatiques de Web Tours

44 tests Selenium (Python + pytest), classes par type :

| Dossier | Type | Tests |
|---|---|---|
| `tests/FT` | Functional testing | 13 |
| `tests/ET` | Error testing | 16 |
| `tests/BT` | Boundary testing | 8 |
| `tests/PT` | Permission testing | 7 |

Un test verifie le comportement **attendu**. Un echec signale donc un bug de Web Tours,
pas une erreur dans le test. Avec la version fournie, 24 tests reussissent et 20 echouent.

## 1. Demarrer Web Tours (Windows)

1. Installer `strawberry-perl-5.10.1.0.msi`.
2. Extraire `WebTours.zip`, puis lancer `StartServer.bat` depuis son dossier.
3. Verifier http://127.0.0.1:1080/WebTours/index.htm

## 2. Lancer les tests

Prerequis : Python 3.10 ou plus et Google Chrome.

```bat
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m pytest --junitxml=reports\junit.xml --html=reports\rapport.html --self-contained-html
```

- Voir le navigateur pendant les tests : `set HEADLESS=0`
- Un seul type : `.venv\Scripts\python -m pytest tests\FT`
- Resultats : `reports\rapport.html`, `reports\resultats.csv` et `reports\captures`

## 3. Mettre le projet sur Git

```bat
git init
git add .
git commit -m "Tests automatiques Web Tours"
git branch -M main
git remote add origin https://github.com/VOTRE_COMPTE/webtours-tests.git
git push -u origin main
```

## 4. Lancer avec Jenkins

1. Nouveau Item > Pipeline.
2. Definition : *Pipeline script from SCM*, SCM : Git, URL du depot, branche `*/main`.
3. Script Path : `Jenkinsfile`, puis *Lancer un build*.

Le build est **instable** (jaune) a cause des 20 tests en echec : c'est le resultat attendu.
Si Jenkins tourne comme service Windows, Python et Chrome doivent etre installes pour tous les utilisateurs.

## 5. Importer dans Jira et Xray (dossier `jira`)

1. `1_user_stories.csv` et `3_bugs.csv` : importeur CSV de Jira.
2. `2_tests_xray.csv` : Apps > Xray > Test Case Importer > CSV. Associer chaque colonne au champ
   du meme nom ; `Issue Id` regroupe les etapes d'un meme test.
3. Relier chaque test a sa user story : le label du test donne son numero (US-01 a US-06).
4. Creer un Test Plan avec les 44 tests, puis un Test Execution, et saisir les resultats.
