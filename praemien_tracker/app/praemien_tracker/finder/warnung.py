"""Warnhinweis zum KI-Deal-Finder für die Übersicht.

Fehler eines Laufs standen bisher nur im Vorschläge-Tab, eingeklappt unter
dem Lauf-Status. Als die API ab 2.78.0 jede Extraktion ablehnte, fiel das
tagelang niemandem auf: Die Vorschlagsliste sah einfach ruhig aus. Deshalb
zeigt die Übersicht hier eine eigene Karte, sobald der letzte Lauf Fehler
hatte oder der tägliche Lauf ausbleibt.
"""

from __future__ import annotations

import datetime
import re
from collections import Counter
from dataclasses import dataclass, field

from sqlalchemy.orm import Session

from .. import config
from ..models import FinderLauf

# Der tägliche Lauf startet um 6 Uhr. 36 Stunden lassen einen verpassten oder
# verspäteten Lauf durchgehen, melden aber spätestens am zweiten Tag, wenn er
# gar nicht mehr kommt (Scheduler hängt, Add-on lief nachts nicht).
LAUF_UEBERFAELLIG_NACH = datetime.timedelta(hours=36)

_FUND_FEHLER = re.compile(r"^(Extraktion|Themen-Check) für \S+?(?::\s+(?P<rest>.*)|\s+(?P<leer>lieferte kein Ergebnis\.?))$", re.S)
# Die API-Fehler kommen als str(exc) mit eingebettetem Dict - lesbar ist nur
# die "message" darin, der Rest (request_id, Typen) ist für die Übersicht Lärm.
_API_MELDUNG = re.compile(r"""['"]message['"]:\s*['"](?P<m>[^'"]+)['"]""")


@dataclass
class Fehlerart:
    anzahl: int
    text: str


@dataclass
class FinderWarnung:
    titel: str
    zeitpunkt: datetime.datetime | None
    fehlerarten: list[Fehlerart] = field(default_factory=list)
    weitere_arten: int = 0
    # "danger": nichts kam durch (Lauf fehlgeschlagen / bleibt aus);
    # "wait": Lauf lief, aber mit Fehlern.
    farbe: str = "wait"


def _kuerzen(text: str, laenge: int = 140) -> str:
    text = " ".join(text.split())
    return text if len(text) <= laenge else text[: laenge - 1] + "…"


def _fehlerart(meldung: str) -> str:
    """Fasst eine Einzelmeldung so zusammen, dass gleiche Ursachen bei
    verschiedenen Deals denselben Text ergeben - sonst stünden 60 identische
    Zeilen untereinander, die sich nur in der URL unterscheiden."""
    treffer = _FUND_FEHLER.match(meldung.strip())
    if treffer:
        art = treffer.group(1)
        if treffer.group("leer"):
            return f"{art}: lieferte kein Ergebnis"
        rest = treffer.group("rest") or ""
        api = _API_MELDUNG.search(rest)
        return f"{art}: {_kuerzen(api.group('m') if api else rest)}"
    api = _API_MELDUNG.search(meldung)
    if api:
        vorne = meldung.split(":", 1)[0]
        return _kuerzen(f"{vorne}: {api.group('m')}")
    return _kuerzen(meldung.strip())


def fehlerarten(fehler: str | None, max_arten: int = 3) -> tuple[list[Fehlerart], int]:
    """Gruppierte Fehler eines Laufs, häufigste zuerst, plus die Zahl der
    nicht mehr gezeigten Arten."""
    if not fehler:
        return [], 0
    zaehler = Counter(_fehlerart(m) for m in fehler.split("; ") if m.strip())
    sortiert = sorted(zaehler.items(), key=lambda paar: (-paar[1], paar[0]))
    return [Fehlerart(n, t) for t, n in sortiert[:max_arten]], max(0, len(sortiert) - max_arten)


def finder_warnung(db: Session, jetzt: datetime.datetime | None = None) -> FinderWarnung | None:
    """None, wenn mit dem Deal-Finder alles in Ordnung ist."""
    if config.DEMO_MODUS:
        # Im Demo-Modus läuft der Finder nie (siehe main.py) - ein
        # "bleibt aus" wäre dort immer an und damit falsch.
        return None
    jetzt = jetzt or datetime.datetime.utcnow()
    lauf = db.query(FinderLauf).order_by(FinderLauf.id.desc()).first()
    if lauf is None:
        return None

    if lauf.fehler or not lauf.erfolgreich:
        arten, weitere = fehlerarten(lauf.fehler)
        return FinderWarnung(
            titel="Deal-Finder: letzter Lauf fehlgeschlagen" if not lauf.erfolgreich else "Deal-Finder: Fehler im letzten Lauf",
            zeitpunkt=lauf.beendet_am,
            fehlerarten=arten,
            weitere_arten=weitere,
            farbe="danger" if not lauf.erfolgreich else "wait",
        )

    if config.TAEGLICHER_LAUF_AKTIV and lauf.beendet_am and jetzt - lauf.beendet_am > LAUF_UEBERFAELLIG_NACH:
        return FinderWarnung(
            titel="Deal-Finder: kein Lauf seit über einem Tag",
            zeitpunkt=lauf.beendet_am,
            farbe="danger",
        )
    return None


def _arten_menge(fehler: str | None) -> set[str]:
    return {_fehlerart(m) for m in (fehler or "").split("; ") if m.strip()}


def push_nachricht(lauf: FinderLauf, vorheriger: FinderLauf | None) -> str | None:
    """Text für die Push-Nachricht nach einem Lauf, oder None, wenn keine nötig
    ist.

    Gemeldet wird nur, was im vorherigen Lauf noch nicht genauso schiefging:
    Bleibt ein Fehler bestehen (z. B. die API lehnt tagelang ab), käme sonst
    jeden Morgen dieselbe Nachricht - und eine Nachricht, die täglich kommt,
    liest bald niemand mehr. Die Karte auf der Übersicht bleibt ohnehin stehen,
    bis der Fehler weg ist."""
    if lauf.erfolgreich and not lauf.fehler:
        return None
    if vorheriger is not None and vorheriger.erfolgreich == lauf.erfolgreich:
        if _arten_menge(vorheriger.fehler) >= _arten_menge(lauf.fehler):
            return None
    arten, weitere = fehlerarten(lauf.fehler, max_arten=2)
    kopf = "Deal-Finder fehlgeschlagen" if not lauf.erfolgreich else "Deal-Finder mit Fehlern"
    teile = [f"{f.anzahl}× {f.text}" for f in arten]
    if weitere:
        teile.append(f"+{weitere} weitere")
    return f"Prämien-Tracker: {kopf}" + (" – " + " · ".join(teile) if teile else "")
