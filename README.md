# ParaCoffee


[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Django 5.2.20](https://img.shields.io/badge/Django-5.2.20-092E20?style=for-the-badge&logo=django&logoColor=white)](https://www.djangoproject.com/)
[![HTMX](https://img.shields.io/badge/HTMX-HTML%20over%20the%20wire-1F6FEB?style=for-the-badge)](https://htmx.org/)
[![MIT License](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)](LICENSE)
[![Live demo](https://img.shields.io/badge/Live%20demo-ParaCoffee-222222?style=for-the-badge&logo=githubpages&logoColor=white)](https://coffee.paratopic.com)
[![Pages build](https://img.shields.io/github/actions/workflow/status/Sana-Allah-Kheiri/ParaCoffee/pages.yml?branch=main&label=Pages%20build&style=for-the-badge)](https://github.com/Sana-Allah-Kheiri/ParaCoffee/actions/workflows/pages.yml)


An interdimensional coffee-machine simulator built with **Django**, **Python**, **HTMX**, **JavaScript**, **HTML5**, **CSS3**, and **SQLite**.

Designed and maintained by **Sana-Allah Kheiri** as a portfolio project demonstrating full-stack Django architecture, HTMX dynamic interactions, and reproducible static builds.

**Live Demo:** [https://coffee.paratopic.com](https://coffee.paratopic.com)

> **Disclaimer:** *ParaCoffee* is a non-commercial fan and portfolio project. It is not affiliated with, sponsored by, or endorsed by the creators or rights holders of *Rick and Morty*, Udemy, or Angela Yu.

---

## Overview & Narrative

The core concept originated from the classic Day 15 coffee machine project in Angela Yu's *100 Days of Code: The Complete Python Pro Bootcamp*. The narrative draws inspiration from *Rick and Morty* (Season 7, Episode 2), where Rick demands coffee while Morty scrambles to keep the machine operational—framing coffee as an alternative to Rick's flask.

The simulator tracks resource economics using a virtual wallet initialized at **100,000 CrystalCoin units** (cents / 1,000.00 credits).

### Key Features
- **Dynamic Multi-Order System:** Order multiple beverages across various quantities in a single transaction.
- **Resource Inventory Engine:** Real-time stock tracking (water, milk, coffee beans) that calculates inventory deficits upon order placement.
- **Morty Restock Flow:** Interactive restock mechanism utilizing the virtual wallet to purchase missing raw ingredients.
- **Predictive Analytics:** Forecasting module based on bundled historical sales datasets.
- **Dual Architecture:** Server-rendered Django/HTMX implementation for full-stack environments, paired with an exportable client-side static edition.
- **Zero-Cost Sugar:** Sugar remains free and unmetered across all dimensions.

---

## Tech Stack

| Layer | Technology |
| :--- | :--- |
| **Backend** | Python 3.12+, Django 5.2 |
| **Database** | SQLite (development & local testing) |
| **Frontend** | Django Templates, HTMX 1.9.12, Vanilla JavaScript, CSS3 |
| **Forecasting** | Python (`requirements-train.txt` for optional scikit-learn/pandas dependencies) |
| **Static Deployment** | Prebuilt browser build in `pages-ready/`, deployed to GitHub Pages |
| **Tooling** | Git, GitHub Actions, Python `venv`, VS Code, Ubuntu Linux |

---

## Architecture & Editions

ParaCoffee is designed with two distinct operational targets:

```text
                           +---------------------------+
                           |   Browser / Rick (Client) |
                           +-------------+-------------+
                                         |
                 +-----------------------+-----------------------+
                 |                                               |
                 v [Django Edition]                              v [Static Edition]
       +-------------------+                           +-------------------+
       | Templates + HTMX  |                           | pages-ready/      |
       +---------+---------+                           | index.html + JS   |
                 v                                     +---------+---------+
       +-------------------+                                     |
       | lab/views.py      |                                     v
       +----+---------+----+                           +-------------------+
            |         |                                | localStorage &    |
            v         v                                | Client Simulation |
       +---------+  +-------------+                    +-------------------+
       |engine.py|  |prediction.py|
       +----+----+  +------+------+
            |              |
            +-------+------+
                    v
       +-------------------+
       | lab/models.py     |
       | (SQLite Database) |
       +-------------------+
