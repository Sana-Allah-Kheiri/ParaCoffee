# ParaCoffee

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Django 5.2.20](https://img.shields.io/badge/Django-5.2.20-092E20?style=for-the-badge&logo=django&logoColor=white)](https://www.djangoproject.com/)
[![HTMX](https://img.shields.io/badge/HTMX-HTML%20over%20the%20wire-1F6FEB?style=for-the-badge)](https://htmx.org/)
[![MIT License](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)](LICENSE)
[![Live demo](https://img.shields.io/badge/Live%20demo-ParaCoffee-222222?style=for-the-badge&logo=githubpages&logoColor=white)](https://coffee.paratopic.com)
[![Pages build](https://img.shields.io/github/actions/workflow/status/Sana-Allah-Kheiri/ParaCoffee/pages.yml?branch=main&label=Pages%20build&style=for-the-badge)](https://github.com/Sana-Allah-Kheiri/ParaCoffee/actions/workflows/pages.yml)


![Website Preview](lab/static/lab/hero-bg.webp)


An official portfolio of Sana-Allah Kheiri, a big fan of Rick & Morty and a programmer who is preparing for Django Engineer job positions.

This web app is an interdimensional coffee-machine simulator built with Django, Python, HTMX, JavaScript, HTML, CSS, and SQLite.








**Live preview:** https://paratopic.pythonanywhere.com/

> Fan project and portfolio demonstration. ParaCoffee is not affiliated with or endorsed by the creators or rights holders of _Rick and Morty_, Udemy, or Angela Yu.

## The idea

ParaCoffee grew out of my Day 15 coffee-machine exercise in Angela Yu's _100 Days of Code: The Complete Python Pro Bootcamp_. The story also draws inspiration from a coffee moment I associate with _Rick and Morty_, Season 7, Episode 2: Rick orders coffee and Morty keeps the machine supplied. The playful goal is to offer Rick coffee instead of alcohol. An unlimited-CrystalCoin mode is a **future story/design goal**, not a claim about the current implementation: the simulator currently starts with **1,000 CrystalCoins**.

## What it does

- Accepts coffee orders with quantities, including more than one drink type per order.
- Tracks machine resources and computes shortages for an order.
- Lets Morty restock the missing quantities using a virtual CrystalCoin wallet.
- Provides a forecast based on bundled hypothetical coffee-shop sales data.
- Includes a Django application for local use and a separate browser-only build for static hosting.
- Treats sugar as free in the simulation.

This is a simulator. CrystalCoins are fictional and have no monetary value.

## Technology

| Layer                | Technology                                                                    |
| -------------------- | ----------------------------------------------------------------------------- |
| Backend              | Python **3.12.3**, Django                                                     |
| Database             | SQLite for the local Django application                                       |
| Interface            | Django templates, HTMX, HTML, CSS, JavaScript                                 |
| Forecast preparation | Python; optional training dependencies are listed in `requirements-train.txt` |
| Static demonstration | Prebuilt browser-only edition in `pages-ready/`                               |
| Development          | Ubuntu Linux, VS Code, Python `venv`, `pip`, Git, GitHub                      |

The Python version above is the version used in the documented development environment. Check `requirements.txt` for the exact pinned Django version and `requirements-train.txt` for the optional numerical/ML packages.

Install the dependencies:

```
python -m pip install --upgrade pip
pip install -r requirements.txt
```
Apply migrations and start Django:
```
python manage.py migrate
python manage.py runserver

```
Open:
```
http://127.0.0.1:8000/
```


## Architecture




## Editions

ParaCoffee has two editions:

### Django edition

The Django edition runs locally or on a Python application server. It uses:

- Django views and templates
- HTMX partial updates
- Server-side application logic
- SQLite for local development
- Django sessions and database-backed state where applicable

The Django edition serves the interface and handles application requests. 
The browser-only edition is a separate static build; it does not run Django or a server-side SQLite database.

```
Rick / browser
|
+-- Django edition --> templates + HTMX --> lab/views.py
|                                          |
|                                          +--> lab/engine.py
|                                          +--> lab/prediction.py
|                                          +--> lab/models.py --> SQLite
|
+-- Static edition --> pages-ready/index.html
+--> JavaScript simulation and bundled static data
```


### Static edition
## Build the static edition

From the project root:
```bash
python tools/build_pages.py
```
The command generates the deployable static site in: site/



The static edition is generated by `tools/build_pages.py` and deployed to GitHub Pages. It runs entirely in the browser and uses client-side JavaScript and `localStorage`.

The static edition does not run Django, access the SQLite database, or execute server-side Python code.





## Recommended project directory structure

ParaCoffee/
├── manage.py Django command-line entry point
├── paracoffee/ Django project configuration and URL routing
├── lab/ Simulation app, templates, static assets
│ ├── engine.py Simulation rules
│ ├── models.py Persistent Django data models
│ ├── prediction.py Forecast-related application logic
│ ├── views.py Request handlers
│ ├── templates/lab/ Django and HTMX templates
│ └── static/lab/ Styles, scripts, and other assets
├── data/ Bundled hypothetical sales datasets
├── tools/ Training and static-build utilities
├── pages-ready/ Generated static-site output
├── tests/ Python tests and JavaScript parity test
├── requirements.txt Django application dependencies
└── requirements-train.txt Optional forecast-training dependencies

# These are conceptual diagrams, not assertions that each box is a separate deployed service.

## Order flow

```text
+--------+       +-------------------+       +--------------------+
|  Rick  | ----> | Select drinks and | ----> | Calculate required |
|        |       | cup quantities    |       | resources          |
+--------+       +-------------------+       +---------+----------+
|
+----------------+----------------+
|                                 |
Enough stock?                     Shortage?
|                                 |
v                                 v
Prepare order                Calculate exact lacks
|                                 |
v                                 v
Update inventory             Morty restocks using
and UI state                 CrystalCoins, then retry
```

## Components

```text
+----------------+       orders       +----------------------+
| Rick (browser) | -----------------> | UI: templates / HTMX |
+----------------+                    +----------+-----------+
|
v
+----------+-----------+
| Django request views  |
+----+-------------+---+
|             |
v             v
+------+-----+  +----+-----------+
| Simulation |  | Forecast logic |
| rules      |  +----------------+
+------+-----+
|
v
+------+-----+
| SQLite data |
+------------+

```

## Data and forecasting

- The bundled hypothetical sales files live in data/
- Forecasting functionality of this project is educational simulation based on synthetic data, not as validated predictions of real-world coffee demand

## How to Run ParaCOffee locally on Ubuntu

- From the directory containing manage.py:

```bash
python3 --version
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --timeout 120 --retries 10 -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Open http://127.0.0.1:8000/. In VS Code, select .venv/bin/python using Python: Select Interpreter. Do not commit .venv/, local secrets, or a development database containing personal data.

## Optional forecast-training environment for data scientists working on coffee supply chain or demand forecast projects

```bash
python -m pip install --timeout 120 --retries 10 -r requirements-train.txt
```

## How to Test it locally

```bash
python manage.py test
```
The test suite covers the simulation engine, forecasting behavior, and Django views.






The repository also contains tests/parity.cjs for JavaScript parity checks. Run it with Node.js when checking changes shared between the Django and static editions.


## Security and configuration

- Do not commit `.env` files, private keys, passwords, or production credentials.
- Do not commit `db.sqlite3` or other local database state.
- Set `PARACOFFEE_SECRET_KEY` through the deployment environment when running with `DEBUG=False`.
- Configure `ALLOWED_HOSTS` for the actual deployment domains.
- Use HTTPS in production.
- Use PostgreSQL or another production database instead of SQLite for a multi-user deployment.
- Review third-party asset licenses before redistributing the project or its artwork.



## Deployment plan

The GitHub Actions workflow packages this directory for GitHub Pages deployment.
## Run the Django edition locally
```

Create and activate a virtual environment:
```bash
python3 -m venv .venv
source .venv/bin/activate
```
On Windows PowerShell:
```
py -m venv .venv
.venv\Scripts\Activate.ps1

```
Install the dependencies:





- Stage 1: Railway preview for initial test before pushing it on your own domain.
- Stage 2: coffee.paratopic.com

## License and fan content

> The intended license for original ParaCoffee code is GNU AGPL-3.0-only, once the repository’s LICENSE file and relevant headers have been checked and updated consistently. That license permits reuse subject to its conditions; it does not require contacting me for prior permission.

> Third-party dependencies retain their own licenses. Fictional characters, names, and any character artwork may be subject to third-party rights and are not relicensed by the software license. Review or replace such assets before publicly distributing or hosting them. This project is unofficial and makes no endorsement claim.


## Future Directions to add business value to this project
- Coffee Online-shop with USDT (BEP20) to buy 1000 Crystal Coins with 1 USDT
- Internationalization using Rosetta editor in Django
- Translating this funny project to android app using Dart/Flutter
- User authentication scaffolding
- Publishing "Be Rick's guest for an inter-dimensional coffee" campaign to increase number of active users


## Credits

- Original console exercise: my Day 15 implementation from Angela Yu’s 100 Days of Code: The Complete Python Pro Bootcamp.
- Narrative source of inspiration: Rick and Morty, Season 7, Episode 2, subject to verification of the exact scene/episode reference.
- ParaCoffee web application and simulator: Sana-Allah Kheiri.
- Thank you Railway for free Python hosting plan
- Thank you my hosting for hosting paratopic.com and its subdomains
