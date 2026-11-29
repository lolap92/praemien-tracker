"""Warnkarte zum KI-Deal-Finder auf der Übersicht (finder/warnung.py).

Anlass: Ab 2.78.0 lehnte die API jede Extraktion mit "Schema is too complex"
ab. Das stand nur eingeklappt im Vorschläge-Tab und fiel tagelang nicht auf.
"""

from __future__ import annotations

import datetime

import pytest
from fastapi.testclient import TestClient

from praemien_tracker import config
from praemien_tracker.finder.warnung import fehlerarten, finder_warnung
from praemien_tracker.main import app
from praemien_tracker.models import FinderLauf

client = TestClient(app)

JETZT = datetime.datetime(2026, 11, 29, 10, 0)

API_FEHLER = (
    "Error code: 400 - {'type': 'error', 'error': {'type': 'invalid_request_error', "
    "'message': 'Schema is too complex.'}, 'request_id': 'req_%s'}"
)


@pytest.fixture(autouse=True)
def kein_demo(monkeypatch):
    monkeypatch.setattr(config, "DEMO_MODUS", False)
    monkeypatch.setattr(config, "TAEGLICHER_LAUF_AKTIV", True)


def _lauf(db, *, erfolgreich=True, fehler=None, beendet_am=JETZT - datetime.timedelta(hours=4)):
    db.add(FinderLauf(erfolgreich=erfolgreich, fehler=fehler, beendet_am=beendet_am))
    db.commit()


def test_gleiche_api_fehler_verschiedener_deals_werden_zusammengefasst():
    fehler = "; ".join(
        [f"Extraktion für https://www.mydealz.de/deals/deal-{i}: {API_FEHLER % i}" for i in range(60)]
        + ["Extraktion für https://www.mydealz.de/deals/x lieferte kein Ergebnis."]
    )

    arten, weitere = fehlerarten(fehler)

    assert arten[0].anzahl == 60
    assert arten[0].text == "Extraktion: Schema is too complex."
    assert arten[1].text == "Extraktion: lieferte kein Ergebnis"
    assert weitere == 0


def test_quellenausfall_bleibt_lesbar():
    arten, _ = fehlerarten("spartanien nicht erreichbar: Timeout")

    assert arten[0].text == "spartanien nicht erreichbar: Timeout"


def test_nur_die_haeufigsten_arten_plus_rest():
    fehler = "; ".join(f"Quelle {i} nicht erreichbar" for i in range(5))

    arten, weitere = fehlerarten(fehler, max_arten=3)

    assert len(arten) == 3
    assert weitere == 2


def test_fehlerfreier_aktueller_lauf_ergibt_keine_warnung(db):
    _lauf(db)

    assert finder_warnung(db, jetzt=JETZT) is None


def test_ohne_jeden_lauf_keine_warnung(db):
    assert finder_warnung(db, jetzt=JETZT) is None


def test_teilweise_fehler_ergibt_gelbe_warnung(db):
    _lauf(db, fehler=f"Extraktion für https://a: {API_FEHLER % 1}")

    warnung = finder_warnung(db, jetzt=JETZT)

    assert warnung.farbe == "wait"
    assert warnung.fehlerarten[0].text == "Extraktion: Schema is too complex."


def test_fehlgeschlagener_lauf_ergibt_rote_warnung(db):
    _lauf(db, erfolgreich=False, fehler="Lauf abgebrochen: kaputt")

    warnung = finder_warnung(db, jetzt=JETZT)

    assert warnung.farbe == "danger"
    assert "fehlgeschlagen" in warnung.titel


def test_ausbleibender_taeglicher_lauf_wird_gemeldet(db):
    _lauf(db, beendet_am=JETZT - datetime.timedelta(hours=40))

    warnung = finder_warnung(db, jetzt=JETZT)

    assert warnung is not None
    assert "kein Lauf" in warnung.titel


def test_ausbleiben_egal_wenn_taeglicher_lauf_abgeschaltet(db, monkeypatch):
    monkeypatch.setattr(config, "TAEGLICHER_LAUF_AKTIV", False)
    _lauf(db, beendet_am=JETZT - datetime.timedelta(days=10))

    assert finder_warnung(db, jetzt=JETZT) is None


def test_im_demo_modus_keine_warnung(db, monkeypatch):
    monkeypatch.setattr(config, "DEMO_MODUS", True)
    _lauf(db, erfolgreich=False, fehler="kaputt")

    assert finder_warnung(db, jetzt=JETZT) is None


def test_uebersicht_zeigt_die_warnung(db):
    _lauf(db, fehler=f"Extraktion für https://a: {API_FEHLER % 1}", beendet_am=datetime.datetime.utcnow())

    html = client.get("/overview").text

    assert "Fehler im letzten Lauf" in html
    assert "Schema is too complex." in html


def test_vorschlaege_zeigen_fehler_gruppiert(db):
    fehler = "; ".join(f"Extraktion für https://a/{i}: {API_FEHLER % i}" for i in range(3))
    _lauf(db, fehler=fehler, beendet_am=datetime.datetime.utcnow())

    html = client.get("/vorschlaege").text

    assert "3×" in html
    assert "Alle Meldungen im Wortlaut" in html


from praemien_tracker.finder.warnung import push_nachricht  # noqa: E402


def _l(erfolgreich=True, fehler=None):
    return FinderLauf(erfolgreich=erfolgreich, fehler=fehler)


def test_push_bei_neuem_fehler_nach_fehlerfreiem_lauf():
    assert push_nachricht(_l(fehler="spartanien nicht erreichbar: Timeout"), _l()) == (
        "Prämien-Tracker: Deal-Finder mit Fehlern – 1× spartanien nicht erreichbar: Timeout"
    )


def test_kein_push_wenn_derselbe_fehler_schon_im_vorherigen_lauf_war():
    """Die Anzahl darf schwanken (heute 3, gestern 60 betroffene Deals) - es
    zählt die Fehlerart, nicht wie oft sie auftrat."""
    gestern = _l(fehler="; ".join(f"Extraktion für https://a/{i}: {API_FEHLER % i}" for i in range(60)))
    heute = _l(fehler="; ".join(f"Extraktion für https://b/{i}: {API_FEHLER % i}" for i in range(3)))

    assert push_nachricht(heute, gestern) is None


def test_push_wenn_eine_neue_fehlerart_hinzukommt():
    gestern = _l(fehler="spartanien nicht erreichbar: Timeout")
    heute = _l(fehler="spartanien nicht erreichbar: Timeout; Lauf abgebrochen: kaputt", erfolgreich=True)

    assert push_nachricht(heute, gestern) is not None


def test_push_wenn_lauf_jetzt_ganz_scheitert():
    gestern = _l(fehler="Lauf abgebrochen: kaputt")
    heute = _l(erfolgreich=False, fehler="Lauf abgebrochen: kaputt")

    assert push_nachricht(heute, gestern).startswith("Prämien-Tracker: Deal-Finder fehlgeschlagen")


def test_kein_push_bei_fehlerfreiem_lauf():
    assert push_nachricht(_l(), _l(fehler="x")) is None
