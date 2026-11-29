"""Rohtext über die Anthropic-API in strukturierte Felder übersetzen.

Zweistufig, wie im Konzept festgelegt: zuerst ein Themen-Check (ist das
überhaupt ein Konto-/Depot-Neukundenprämien-Angebot?), erst bei "ja" die
teurere Struktur-Extraktion. Die KI übersetzt Text in Felder - ob ein Fund
am Ende vorgeschlagen wird, entscheidet ausschließlich matching.py als
gewöhnlicher, deterministischer Code.

Der Anthropic-Client wird als Parameter übergeben (kein Modul-globaler
Client) - so lässt sich diese Datei mit einem Fake-Client testen, ohne
Netzwerk oder echten API-Key.
"""

from __future__ import annotations

import logging
from typing import Literal, Protocol

from pydantic import BaseModel, ConfigDict

logger = logging.getLogger("praemien_tracker.finder")


def _alle_felder_pflicht(schema: dict, _cls: type) -> None:
    """Meldet der API jedes Feld als Pflichtfeld, auch die mit Default.

    Die API übersetzt das Schema in eine Grammatik, und jedes optionale Feld
    verdoppelt grob einen Teil davon. Mit 17 optionalen Feldern (davon 4 je
    Bedingung in einer Liste) lehnte sie die Extraktion ab 2.78.0 mit
    "Schema is too complex" ab - jeder neue Fund wurde aussortiert. Als
    Pflichtfeld schreibt die KI den Default (null, false, []) eben selbst hin.
    Die Defaults der Klassen bleiben trotzdem nötig: Sie gelten beim Einlesen
    alter Cache-Einträge (model_validate), die das Feld noch nicht kennen -
    json_schema_extra ändert nur das an die API geschickte Schema."""
    schema["required"] = list(schema.get("properties", {}))


class RelevanzErgebnis(BaseModel):
    ist_relevant: bool


class BedingungExtraktion(BaseModel):
    model_config = ConfigDict(json_schema_extra=_alle_felder_pflicht)

    beschreibung: str
    # erfuellt: keine Hürde erkennbar. zu_pruefen: unklar formuliert.
    # nicht_erfuellt: eindeutig eine Hürde (z.B. "Gehaltseingang zwingend
    # erforderlich"). Ein Einkommens-Eingang ist nie erfuellt (siehe
    # EXTRAKTION_PROMPT und matching.einkommen_gefordert), nur ein
    # ausdrücklich beliebiger Geldeingang.
    einschaetzung: Literal["erfuellt", "zu_pruefen", "nicht_erfuellt"]
    # Strukturierte Kennzahlen der Auflage, sofern im Text ausdrücklich
    # genannt - erlauben eine kompakte Darstellung ("2× · 50 € · 4 Wochen") und
    # eine spätere maschinelle Prüfung. Jeweils None, wenn die Größe im Text
    # nicht vorkommt: nicht raten, der Freitext in beschreibung bleibt die
    # verbindliche Quelle.
    anzahl: int | None = None  # geforderte Anzahl (z.B. Kartenzahlungen)
    betrag_euro: float | None = None  # zugehöriger Mindest-/Umsatzbetrag in Euro
    frist_wochen: int | None = None  # Frist in Wochen (1 Monat = 4 Wochen)
    # Für welche Teilprämie diese Bedingung erfüllt werden muss - kurzer Label
    # aus Betrag und Zweck der zugehörigen Teilprämie (z.B. "250 € für den
    # Kontowechselservice"). None, wenn die Bedingung eine Grundvoraussetzung
    # fürs gesamte Angebot ist (z.B. Neukunde sein) oder es nur eine einzige
    # Prämie gibt. Erlaubt der/dem Nutzer/in zu erkennen, welche Auflagen sich
    # weglassen lassen, wenn ein Teilbetrag bewusst nicht mitgenommen wird.
    gilt_fuer: str | None = None


class PraemieExtraktion(BaseModel):
    """Eine einzelne Teilprämie eines Angebots. Ein Angebot bringt häufig
    mehrere Prämien mit unterschiedlichen Voraussetzungen mit (z.B. 50 EUR von
    Spartanien für die Kontoeröffnung plus 250 EUR von der Bank für den
    Kontowechselservice)."""

    betrag: float
    # Wer die Prämie zahlt, aus dem Text (z.B. "Spartanien", "Santander").
    geber: str
    # Wofür es diese Teilprämie gibt (z.B. "für die Kontoeröffnung").
    wofuer: str


class AngebotExtraktion(BaseModel):
    model_config = ConfigDict(json_schema_extra=_alle_felder_pflicht)

    bank_name: str
    kontoart: str
    praemie_betrag: float
    # Prämie ohne festen Geldbetrag (Gratisaktie, ETF-Anteil, Gutschein,
    # Sachprämie): praemie_art "sachpraemie". praemie_bis ist der Höchstwert
    # bei schwankendem Wert ("Gratisaktie im Wert von bis zu 100 €"),
    # praemie_betrag dann der sichere Mindestwert (oft 0). Defaults für alte
    # Cache-Einträge, die diese Felder noch nicht kennen (siehe lauf.py:
    # solche Einträge mit Prämie 0 werden einmalig neu extrahiert).
    praemie_art: Literal["geld", "sachpraemie"] = "geld"
    praemie_bis: float | None = None
    praemie_beschreibung: str | None = None
    # Monate bis wieder Neukunde bei derselben Bank, aus dem Angebotstext.
    # None, wenn im Text keine Sperrfrist erkennbar ist - wird in matching.py
    # zu "zu_pruefen", nicht zu "automatisch_abgelehnt".
    sperrfrist_monate: int | None = None
    # Worauf sich "Neukunde" bezieht: "bank" = noch gar kein Produkt bei
    # dieser Bank (der Normalfall), "produkt" = nur kein Produkt derselben
    # Art (z.B. "wer noch kein Girokonto bei uns hat" - ein Depot dort wäre
    # dann kein Hindernis). None, wenn der Text es nicht sagt; matching.py
    # behandelt das wie "bank". Default None auch für alte Cache-Einträge.
    neukunde_bezug: Literal["bank", "produkt"] | None = None
    # Die Neukunden-Definition aus dem Text, kurz (z.B. "kein Girokonto bei
    # der norisbank in den letzten 24 Monaten").
    neukunde_hinweis: str | None = None
    # Ob das Angebot (auch) für Minderjährige offensteht (z.B. Kinderdepot,
    # Junior-Konto). Steuert in lauf.py, ob minderjährigen Inhabern der Fund
    # überhaupt vorgeschlagen wird. Default False (konservativ): fehlt das
    # Feld in einem alten Cache-Eintrag oder ist es unklar, gilt der Deal als
    # nicht für Kinder - Erwachsenen-Angebote werden Kindern dann nicht
    # vorgeschlagen.
    fuer_kinder: bool = False
    # Ob das Angebot ein reines Geschäftskunden-/Firmenkundenangebot ist
    # (Geschäftskonto, Firmendepot, Angebot nur für Gewerbetreibende,
    # Selbstständige oder Freiberufler in dieser Eigenschaft). Führt in
    # matching.py zur automatischen Ablehnung - solche Konten lassen sich
    # privat nicht eröffnen. Default False (konservativ): fehlt das Feld in
    # einem alten Cache-Eintrag oder ist die Zielgruppe unklar, gilt das
    # Angebot als Privatkundenangebot und wird nicht ausgeschlossen.
    nur_geschaeftskunden: bool = False
    # Angebotene Verfahren zur Identifikation bei der Kontoeröffnung, soweit
    # im Text genannt: "eid" (Online-Ausweisfunktion des Personalausweises,
    # z.B. per AusweisApp/Nect/"eID"), "video" (VideoIdent), "post"
    # (PostIdent in der Filiale), "filiale" (Identifikation in einer
    # Bankfiliale). Leer = im Text nicht erkennbar. Rein informativ (siehe
    # matching.ident_einordnung), keine Ablehnung. Default [] für alte
    # Cache-Einträge.
    identifikation: list[Literal["eid", "video", "post", "filiale"]] = []
    # Einzelne Teilprämien mit je eigener Voraussetzung (z.B. 50 EUR von
    # Spartanien für die Kontoeröffnung plus 250 EUR von der Bank für den
    # Kontowechselservice). Leer lassen, wenn es nur eine einzige Prämie ohne
    # sinnvolle Aufteilung gibt - dann zählt allein praemie_betrag.
    praemien: list[PraemieExtraktion] = []
    bedingungen: list[BedingungExtraktion]
    # Kontoführungsgebühren des beworbenen Kontos: "kostenlos" (keine
    # Gebühr), "vermeidbar" (Gebühr entfällt bei regelmäßiger Aktivität,
    # z.B. Geldeingang ab 700 €), "fest" (Gebühr fällt in jedem Fall an).
    # None, wenn der Text nichts dazu sagt - nicht raten. Default None auch
    # für alte Cache-Einträge, die das Feld noch nicht kennen.
    kontofuehrung: Literal["kostenlos", "vermeidbar", "fest"] | None = None
    # Monatliche Gebühr in Euro, wenn eine genannt ist (bei "vermeidbar" die
    # Gebühr, die ohne die Aktivität anfällt).
    kontofuehrung_euro_monat: float | None = None
    # Kurz, wodurch die Gebühr entfällt bzw. was sonst dazu gesagt wird
    # (z.B. "entfällt ab 700 € Geldeingang pro Monat", "kostenlos bis 30
    # Jahre").
    kontofuehrung_hinweis: str | None = None


class AnthropicMessagesClient(Protocol):
    """Nur der Ausschnitt der Anthropic-SDK-Oberfläche, den dieses Modul
    braucht - erlaubt in Tests einen einfachen Fake statt eines echten
    Clients."""

    messages: object


THEMEN_CHECK_PROMPT = """\
Prüfe, ob der folgende Text ein Angebot für eine Neukunden-Prämie bei \
Eröffnung eines Girokontos, Tagesgeldkontos, Depots oder einer Kreditkarte \
(mit Prämie) beschreibt - im Unterschied zu z.B. Versicherungen, reinen \
Gutscheincodes, Kreditkarten ohne Prämie oder anderen Themen.

Beurteile nur das im Titel bzw. Hauptteil beschriebene Hauptangebot. \
Ignoriere Kommentare, Randspalten, andere nur nebenbei verlinkte Deals und \
Blog-Beiwerk - ein solcher Nebentreffer macht den Text nicht relevant.

Text:
{text}"""

EXTRAKTION_PROMPT = """\
Extrahiere aus dem folgenden Angebotstext für eine Bank-Neukunden-Prämie \
die strukturierten Angaben.

Beziehe dich ausschließlich auf die aktuell beworbene Aktion. Der Text kann \
zusätzlich Kommentare, Fußnoten, andere verlinkte Deals sowie erkennbar \
abgelaufene oder frühere Aktionen (alte Beträge/Zeiträume) enthalten - solche \
Nebeninhalte ignorierst du vollständig.

- bank_name: Name der Bank/des Instituts.
- kontoart: Art des Kontos (z.B. "Girokonto", "Tagesgeld", "Depot", \
"Kreditkarte").
- praemie_betrag: Gesamte Prämiensumme in Euro als Zahl (nur die Zahl, ohne \
Währungszeichen). Wenn mehrere Teilprämien genannt sind, die Summe. Bei einer \
Prämie mit schwankendem Wert (z.B. "Gratisaktie im Wert von bis zu 100 €") \
nur der sicher garantierte Mindestwert - 0, wenn keiner genannt ist.
- praemie_art: "geld" für eine Geldprämie (Gutschrift, Überweisung, \
Cashback), "sachpraemie" für alles andere mit Geldwert: Gratisaktie, \
ETF-Anteil, Gutschein, Sachprämie. Eine Sachprämie mit festem Wert (z.B. \
"ETF im Wert von 80 €") hat praemie_betrag 80.
- praemie_bis: Nur bei schwankendem Wert der genannte Höchstwert in Euro als \
Zahl (bei "Gratisaktie bis zu 100 €" also 100), sonst null.
- praemie_beschreibung: Nur bei praemie_art "sachpraemie" oder schwankendem \
Wert eine kurze Beschreibung der Prämie, z.B. "Gratisaktie im Wert von bis \
zu 100 €", sonst null.
- praemien: Wenn sich die Gesamtprämie aus mehreren Teilprämien mit \
unterschiedlichen Voraussetzungen zusammensetzt (z.B. "50 EUR von Spartanien \
für die Kontoeröffnung" und "250 EUR von der Bank für den \
Kontowechselservice"), jede Teilprämie einzeln auflisten mit: betrag (Zahl in \
Euro), geber (wer zahlt, z.B. "Spartanien" oder der Bankname) und wofuer \
(kurz, wofür es diese Teilprämie gibt). Gibt es nur eine einzige Prämie ohne \
sinnvolle Aufteilung, eine leere Liste zurückgeben.
- sperrfrist_monate: Anzahl Monate, die seit einer vorherigen Kündigung bei \
dieser Bank vergangen sein müssen, um wieder als Neukunde zu gelten - aus \
Formulierungen wie "Kündigung darf nicht in den letzten 12 Monaten erfolgt \
sein". Bei einer Mehrdeutigkeit wie "6 oder 12 Monate" die kürzere Zahl \
übernehmen. Lässt sich aus dem Text keine Sperrfrist erkennen, dieses Feld \
weglassen (null) - nicht raten.
- neukunde_bezug: Worauf sich die Neukunden-Voraussetzung bezieht:
  - "bank": man darf noch gar kein Kunde dieser Bank sein bzw. gewesen sein, \
egal mit welchem Produkt (z.B. "Sie waren in den letzten 12 Monaten nicht \
Kunde der Bank", "keine bestehende Kundenbeziehung").
  - "produkt": nur ein Produkt derselben Art ist ausgeschlossen, andere \
Produkte der Bank stören nicht (z.B. "wer noch kein Girokonto bei uns hat", \
"auch Bestandskunden mit Depot können teilnehmen").
  Sagt der Text nichts dazu, null - nicht raten.
- neukunde_hinweis: die Neukunden-Definition aus dem Text in einem kurzen \
Satz (z.B. "kein Girokonto in den letzten 24 Monaten"), sonst null.
- fuer_kinder: true nur, wenn das Angebot ausdrücklich (auch) für \
Minderjährige/Kinder offensteht - z.B. ein Kinderdepot, Junior-Depot, \
Junior-Konto oder Kinder-Tagesgeld, oder wenn der Text explizit sagt, dass \
Minderjährige teilnehmen können. Im Zweifel false (die meisten \
Neukunden-Prämien setzen Volljährigkeit voraus).
- nur_geschaeftskunden: true nur, wenn sich das Angebot ausschließlich an \
Geschäfts-/Firmenkunden richtet - z.B. ein Geschäftskonto, Businesskonto, \
Firmendepot oder ein Angebot ausdrücklich nur für Gewerbetreibende, \
Selbstständige oder Freiberufler in dieser Eigenschaft. Ein Angebot, das \
Privatpersonen offensteht, ist false - auch dann, wenn Selbstständige es \
ebenfalls nutzen dürfen. Im Zweifel false (die meisten Neukunden-Prämien \
richten sich an Privatkunden).
- identifikation: Liste der Verfahren, mit denen man sich laut Text bei der \
Kontoeröffnung identifizieren kann - "eid" für die Online-Ausweisfunktion \
des Personalausweises (eID, AusweisApp, Nect mit Ausweis-Chip, "mit dem \
Smartphone den Ausweis auslesen"), "video" für VideoIdent/Video-Chat, \
"post" für PostIdent in einer Postfiliale, "filiale" für Identifikation in \
einer Bankfiliale. Alle genannten Verfahren aufführen. Nur aufnehmen, was \
der Text ausdrücklich nennt; ist nichts dazu erkennbar, eine leere Liste.
- bedingungen: ALLE einzelnen Bedingungen, die für die Prämie erfüllt werden \
müssen (z.B. Mindesteinlage, Kontoeröffnung online, TAN-Verfahren aktivieren, \
Anzahl Kartenzahlungen, Mindestumsatz, Gehaltseingang, Vertragslaufzeit). \
Suche sie im gesamten Text, ausdrücklich auch in Fußnoten, Kleingedrucktem \
und Abschnitten wie "Bonusbedingungen" - die eigentliche Auflage steht oft \
nicht im Einleitungssatz. Jede Bedingung einzeln mit eigener beschreibung und \
einschaetzung.
  Übernimm in die beschreibung alle konkreten Zahlen einer zusammengehörenden \
Auflage wörtlich: geforderte Anzahl, Mindest-/Umsatzbeträge, Fristen und \
Reihenfolge. Fasse mehrere Zahlen einer Auflage NICHT zu "Karte nutzen" \
zusammen. Gutes Beispiel für eine beschreibung: "Kreditkarte innerhalb von \
4 Wochen nach Kontoeröffnung mindestens 2x für insgesamt 50 € einsetzen".
  Fülle zusätzlich, sofern im Text ausdrücklich genannt, die strukturierten \
Felder der Bedingung (sonst weglassen/null, nicht raten):
    - anzahl: geforderte Anzahl (z.B. 2 bei "mindestens 2x einsetzen").
    - betrag_euro: zugehöriger Mindest-/Umsatzbetrag in Euro als Zahl.
    - frist_wochen: Frist in Wochen; rechne dabei 1 Monat = 4 Wochen, 3 Monate \
= 12 Wochen.
    - gilt_fuer: Nur wenn die Prämie in Teilbeträge mit je eigenen Auflagen \
zerfällt und diese Bedingung nur einen bestimmten Teilbetrag freischaltet: ein \
kurzer Label aus Betrag und Zweck der zugehörigen Teilprämie, passend zu den \
praemien-Einträgen (z.B. "250 € für den Kontowechselservice"). Für \
Grundvoraussetzungen, die das ganze Angebot betreffen (z.B. Neukunde sein, \
Konto online eröffnen), oder wenn es nur eine einzige Prämie gibt, null lassen.
  einschaetzung je Bedingung:
  - "erfuellt": keine erkennbare Hürde für einen typischen Neukunden (z.B. \
"3 Kartenzahlungen im ersten Monat").
  - "nicht_erfuellt": eindeutig eine Hürde laut Text, z.B. ein zwingend \
geforderter regelmäßiger Gehaltseingang.
  Wird ein Eingang von Gehalt, Lohn, Rente, BAföG oder sonstigem Einkommen \
verlangt, ist das NIE "erfuellt" - auch nicht mit Zusätzen wie "oder \
ähnlich", "Einkommenseingang" oder "regelmäßiger Eingang (z.B. Gehalt)": \
"nicht_erfuellt", wenn eindeutig nur Einkommen zählt, sonst "zu_pruefen". \
Als "erfuellt" zählt nur ein ausdrücklich beliebiger Geldeingang, z.B. \
"Überweisung von einem eigenen Konto genügt" oder "beliebiger Zahlungseingang".
  - "zu_pruefen": unklar formuliert oder nicht eindeutig aus dem Text zu \
beurteilen.
Ist im Text keine Bedingung erkennbar, eine leere Liste zurückgeben.
- kontofuehrung: Kontoführungsgebühren des beworbenen Kontos (bei einer \
Kreditkarte die Jahresgebühr, umgerechnet pro Monat):
  - "kostenlos": keine Kontoführungsgebühr, ohne Bedingung (z.B. "kostenloses \
Girokonto", Tagesgeld oder Depot ohne Depotgebühren).
  - "vermeidbar": die Gebühr entfällt, wenn man regelmäßig etwas tut - z.B. \
monatlicher Geldeingang ab einem Betrag, eine Mindestzahl an Buchungen oder \
Kartenzahlungen.
  - "fest": die Gebühr fällt in jedem Fall an. Auch eine nur altersabhängige \
Gebührenfreiheit ("kostenlos bis 30 Jahre, danach 3,90 €") ist "fest" - \
schreibe die Altersgrenze dann in kontofuehrung_hinweis.
  Ist zu Gebühren nichts erkennbar, null - nicht raten.
- kontofuehrung_euro_monat: die monatliche Gebühr in Euro als Zahl, sofern \
genannt (bei "vermeidbar" die Gebühr, die ohne die Aktivität anfällt; bei \
"kostenlos" 0), sonst null.
- kontofuehrung_hinweis: kurz, wodurch die Gebühr entfällt oder was sonst \
wichtig ist (z.B. "entfällt ab 700 € Geldeingang pro Monat", "kostenlos bis \
30 Jahre"), sonst null.

Angebotstext:
{text}"""


def ist_relevantes_angebot(client: AnthropicMessagesClient, roh_text: str, *, model: str) -> bool:
    """Themen-Check: erst bei True lohnt sich die teurere Struktur-Extraktion."""
    antwort = client.messages.parse(
        model=model,
        max_tokens=256,
        messages=[{"role": "user", "content": THEMEN_CHECK_PROMPT.format(text=roh_text)}],
        output_format=RelevanzErgebnis,
    )
    ergebnis = getattr(antwort, "parsed_output", None)
    if ergebnis is None:
        logger.warning("Themen-Check lieferte kein auswertbares Ergebnis (stop_reason=%s)", getattr(antwort, "stop_reason", "?"))
        return False
    return bool(ergebnis.ist_relevant)


def extrahiere_angebot(client: AnthropicMessagesClient, roh_text: str, *, model: str) -> AngebotExtraktion | None:
    """Struktur-Extraktion. None, wenn die KI kein auswertbares Ergebnis liefert
    (z.B. Refusal) - der Fund wird dann in lauf.py übersprungen und geloggt,
    nicht stillschweigend verworfen."""
    antwort = client.messages.parse(
        model=model,
        max_tokens=2048,
        messages=[{"role": "user", "content": EXTRAKTION_PROMPT.format(text=roh_text)}],
        output_format=AngebotExtraktion,
    )
    ergebnis = getattr(antwort, "parsed_output", None)
    if ergebnis is None:
        logger.warning(
            "Struktur-Extraktion lieferte kein auswertbares Ergebnis (stop_reason=%s)",
            getattr(antwort, "stop_reason", "?"),
        )
    return ergebnis
