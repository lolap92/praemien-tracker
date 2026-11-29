# Changelog

## 2.82.0

Neue Fehler des KI-Deal-Finders kommen jetzt auch als Push-Nachricht aufs Handy.

- **Nachricht nach einem Lauf mit Fehlern (`finder/lauf.py: _fehler_melden`, `finder/warnung.py: push_nachricht`).** Die Warnkarte aus 2.81.0 sieht man nur, wenn man die App öffnet. Jetzt schickt der Lauf zusätzlich eine Nachricht über dasselbe Skript und an dieselben Geräte wie bei neuen Vorschlägen, z. B. „Prämien-Tracker: Deal-Finder mit Fehlern – 60× Extraktion: Schema is too complex.". Abschalten lässt sie sich zusammen mit den Vorschlags-Nachrichten über „Benachrichtigungen aktiv".
- **Nur bei neuen Problemen.** Steht dieselbe Fehlerart schon im vorherigen Lauf, kommt keine zweite Nachricht – sonst käme bei einem hartnäckigen Fehler jeden Morgen dieselbe, und die liest bald niemand mehr. Die Karte auf der Übersicht bleibt stehen, bis der Fehler weg ist. Eine neue Fehlerart oder ein Lauf, der jetzt ganz scheitert, meldet sich wieder.
- **Was keine Nachricht auslöst:** ein ausbleibender täglicher Lauf (ohne Lauf gibt es niemanden, der sie schicken könnte – dafür bleibt die rote Karte) und übersprungene Läufe ohne API-Schlüssel oder ohne Inhaber.

## 2.81.0

Probleme des KI-Deal-Finders stehen jetzt ganz oben auf der Übersicht.

- **Warnkarte über „Jetzt dran" (`finder/warnung.py`, `templates/overview.html`).** Bisher standen Fehler eines Laufs nur im Vorschläge-Tab, eingeklappt unter dem Lauf-Status. Als die API ab 2.78.0 jede Extraktion ablehnte („Schema is too complex"), fiel das tagelang nicht auf: Eine leere Vorschlagsliste sieht genauso aus wie ein ruhiger Tag ohne neue Angebote. Jetzt erscheint auf der Übersicht eine farbig umrandete Karte, die zum Vorschläge-Tab führt:
  - **gelb**, wenn der letzte Lauf Fehler hatte (z. B. einzelne Extraktionen gescheitert, eine Quelle nicht erreichbar),
  - **rot**, wenn der letzte Lauf ganz fehlgeschlagen ist oder der tägliche Lauf seit über 36 Stunden ausbleibt (nur bei eingeschaltetem täglichem Lauf).
  Im Demo-Modus erscheint die Karte nie, dort läuft der Finder nicht.
- **Fehler werden gruppiert.** Statt 60 fast gleicher Meldungen, die sich nur in der Deal-URL unterscheiden, steht dort „60× Extraktion: Schema is too complex.". Bei API-Fehlern wird nur die lesbare Meldung gezeigt, ohne Request-ID und Fehlertypen. Die Übersicht zeigt die drei häufigsten Fehlerarten, der Vorschläge-Tab bis zu zehn und darunter aufklappbar alle Meldungen im Wortlaut.

## 2.80.1

Der KI-Deal-Finder kann neue Funde wieder auswerten.

- **„Schema is too complex" behoben (`finder/extraktion.py`).** Seit 2.78.0 hat die Anthropic-API jede Struktur-Extraktion mit diesem Fehler abgelehnt. Betroffen war also nicht ein einzelner Deal, sondern jeder neue Fund: Er landete unter „Aussortiert", nur bereits gecachte Funde („Schon vorhanden") kamen noch durch. Die API übersetzt das Antwortschema in eine Grammatik, und jedes optionale Feld vergrößert sie grob um das Doppelte. Mit den beiden Neukunden-Feldern aus 2.78.0 waren es 17 optionale Felder, vier davon in jeder Bedingung einer Liste – das war zu viel.
- **Alle Felder sind jetzt Pflichtfelder, aber nur im Schema für die API.** Die KI schreibt den Default (`null`, `false`, leere Liste) dann selbst hin. Beim Einlesen alter Cache-Einträge gelten die Defaults weiter, gecachte Funde bleiben also lesbar. Ein Test stellt sicher, dass kein neues optionales Feld das Problem zurückbringt.
- **Nichts nachzuholen.** Fehlgeschlagene Funde werden nicht gecacht, der nächste Lauf (täglich um 6 Uhr oder „Jetzt suchen") wertet sie neu aus.

## 2.80.0

Prämien landen nicht mehr automatisch als Forecast im Budget-Tracker.

- **Neue Option „Prämien als Forecast in den Budget-Tracker übernehmen" (`budget_sync_aktiv`, Standard: aus).** Bisher legte jede erwartete Bank-Prämie im Budget-Tracker einen Forecast-Eintrag im Topf „Sonderausgaben" an. Ob und wann eine Prämie tatsächlich ankommt, ist aber zu unsicher (Bedingungen, verspätete Auszahlung), um damit ungefragt die Prognose zu erhöhen. Wer die Übernahme weiter möchte, schaltet die Option in der Add-on-Konfiguration ein; beim nächsten Start werden dann alle erwarteten Prämien wieder gemeldet.
- **Bestehende Einträge werden aufgeräumt (`auszahlungs_sync.py`).** Ausgeschaltet meldet die App beim Start für jede Prämie „löschen" statt gar nichts – so verschwinden auch die schon übermittelten offenen Forecast-Einträge, ohne dass man sie im Budget-Tracker suchen muss. Bereits mit einer echten Buchung verknüpfte Einträge bleiben dort erhalten. Zusätzlich räumt der Budget-Tracker ab Version 1.50.0 die offenen Prämien-Einträge selbst einmalig ab, falls ein Event verloren gegangen ist.

## 2.79.2

Der JSON-Endpunkt für die Unterschrift aus 2.79.1 ist wieder entfernt.

- **`POST /inhaber/{id}/unterschrift` gestrichen (`routers/inhaber.py`).** Er war nur dafür gedacht, die Unterschriften einmalig über den App-Proxy des Home-Assistant-MCP-Servers hochzuladen. Die Unterschriften sind inzwischen über die Inhaber-Seite gespeichert, der Endpunkt wird nicht mehr gebraucht. Ein Zugang weniger, über den sich Daten ändern lassen. Hochladen, Ersetzen und Entfernen gehen weiter unter Mehr → Inhaber, gespeicherte Unterschriften bleiben erhalten.

## 2.79.1

Die Unterschrift lässt sich jetzt auch ohne Datei-Upload setzen.

- **Neuer Endpunkt `POST /inhaber/{id}/unterschrift` (`routers/inhaber.py`).** Er nimmt das Bild als Base64 in JSON (`{"bild_base64": "..."}`, auch als `data:`-URI), prüft es wie der Upload auf der Inhaber-Seite und antwortet mit Name und Bildgröße. Ein leerer String entfernt die Unterschrift.
- **Warum.** Der App-Proxy des Home-Assistant-MCP-Servers kann nur JSON senden, keine Datei. Über die Inhaber-Seite (`POST /inhaber`) wäre das auch riskant gewesen: Sie übernimmt immer alle Inhaber samt „minderjährig" aus dem Formular, ein Aufruf nur mit der Unterschrift hätte das Häkchen bei allen anderen gelöscht. Der neue Endpunkt ändert nur die Unterschrift dieses einen Inhabers.

## 2.79.0

Kündigungsbriefe bekommen auf Wunsch die eingescannte Unterschrift des Inhabers.

- **Hochladen unter Mehr → Inhaber (`routers/inhaber.py`, `templates/inhaber.html`).** Bei „Anschrift & Bankverbindung" gibt es je Inhaber das Feld „Unterschrift für Kündigungsbriefe" (PNG oder JPEG, höchstens 2 MB bzw. 2000 Pixel). Die Seite zeigt die hinterlegte Unterschrift als Vorschau. Ohne neue Datei bleibt sie beim Speichern unverändert, „Unterschrift entfernen" löscht sie. Ist ein Bild unbrauchbar, wird nur dieses verworfen, die übrigen Angaben werden gespeichert und die Seite nennt den Grund.
- **Im Brief über dem Namen (`kuendigung_dokumente.py`, `templates/kuendigung_brief.html`).** Druckansicht, PDF und Word setzen die Unterschrift zwischen Grußformel und Namen, höchstens 50 × 12 mm, mit erhaltenem Seitenverhältnis. Transparente PNGs bleiben auch im PDF transparent. Der Brief wird dadurch nicht länger. Rutscht der Name auf eine neue Seite, kommt die Unterschrift mit. Ohne hinterlegte Unterschrift bleibt der Brief wie bisher, mit Platz zum Unterschreiben von Hand.
- **Immer die aktuelle Unterschrift.** Sie wird nicht ins gespeicherte Schreiben kopiert, sondern bei jedem Öffnen vom Inhaber geholt. Damit bekommen auch schon gespeicherte Schreiben die Unterschrift, und eine gelöschte verschwindet überall.
- **Warum ohne Bildbibliothek (`unterschrift.py`).** Wie PDF und Word bisher kommt auch das Bild ohne Pillow aus, das es für armv7 nicht fertig gibt. PNGs werden beim Hochladen einmal entpackt und einheitlich neu gespeichert, JPEGs bleiben unverändert.
- **Datenschutz.** Die Unterschrift liegt nur in der Datenbank der App (und damit im Backup), nicht im Repository. Das Änderungsprotokoll vermerkt nur „Bild (… Bytes)", nie das Bild selbst. Über MCP sieht Claude nur, *ob* eine Unterschrift hinterlegt ist (`unterschrift_hinterlegt`).
- Neue Migration `0030_inhaber_unterschrift` (Spalte `inhaber.unterschrift`). Bankeigene PDF-Formulare bekommen keine Unterschrift.

## 2.78.3

Im Kündigungsbrief steht die eigene Anschrift nicht mehr klein über dem Empfänger.

- **Rücksendezeile entfernt (`templates/kuendigung_brief.html`, `kuendigung_dokumente.py`).** Bisher stand über der Empfängeranschrift noch einmal die eigene Anschrift in einer Zeile („Max Mustermann · Musterweg 1 · 12345 Musterstadt"), mit Strich darunter. Das ist doppelt, weil der Absender ohnehin oben rechts steht, und im Fensterkuvert unnötig. Die Zeile fehlt jetzt in der Druckansicht, im PDF und im Word-Dokument.
- **Empfänger bleibt, wo er war.** Die Empfängeranschrift beginnt weiter auf derselben Höhe wie bisher, damit sie im Fenster des Kuverts sitzt. Bereits gespeicherte Schreiben erscheinen beim nächsten Öffnen oder Herunterladen ebenfalls ohne die Zeile, weil Brief, PDF und Word jedes Mal neu erzeugt werden.

## 2.78.2

Jedes Kündigungsschreiben nennt jetzt das Referenzkonto (IBAN) für ein Restguthaben.

- **Satz wird ergänzt (`kuendigung_assistent.py`).** Bisher stand die IBAN nur in der Standardvorlage. Eine von der KI recherchierte Vorlage ließ sie weg, wenn die Bank sie nicht ausdrücklich verlangt - ein Restguthaben landete dann im Zweifel per Scheck im Briefkasten oder blieb liegen. Fehlt `{iban}` in einer Vorlage, hängt die App jetzt den Satz „Ein eventuell vorhandenes Restguthaben überweisen Sie bitte auf mein Referenzkonto mit der IBAN …" an. Damit fragt der Assistent die IBAN auch ab, wenn sie am Inhaber noch fehlt.
- **Auch für schon gecachte Recherchen.** Die Ergänzung passiert beim Laden der Vorlage, nicht beim Speichern - ältere Recherchen müssen also nicht neu angestoßen werden. Zusätzlich verlangt der Recherche-Prompt das Referenzkonto ausdrücklich.
- **Bezeichnung.** Das Feld am Inhaber heißt jetzt „IBAN des Referenzkontos (für das Restguthaben)". Bankeigene PDF-Formulare bleiben unverändert: Hat ein Formular kein IBAN-Feld, kann die App dort nichts ergänzen.

## 2.78.1

„Deal bearbeiten": Kontoführungsgebühren und Kontonummer tauschen die Plätze.

- **Kontonummer in eigener Zeile (`templates/deal_form.html`).** Bisher stand die Kontonummer neben der Kontoart im halben Feld - eine IBAN passte dort auf dem Handy nicht hinein und war nur abgeschnitten zu sehen. Jetzt steht die Gebühr (ein kurzer Betrag) neben der Kontoart und die Kontonummer darunter über die volle Breite.

## 2.78.0

Neukunde heißt jetzt standardmäßig: noch gar kein Kunde der Bank. Außerdem liest die KI aus dem Angebot, wie die Bank „Neukunde" definiert.

- **Jedes Konto bei der Bank zählt (`finder/matching.py`).** Bisher zählten für „Bin ich hier schon Kunde?" nur Konten derselben Art (seit 2.77.2 derselben Produktfamilie). Ein Tagesgeld bei der norisbank hätte ein Girokonto-Angebot dort also nicht ausgeschlossen. Fast alle Banken verlangen aber, dass man gar keine Kundenbeziehung hat bzw. in den letzten Monaten hatte. Jetzt zählt deshalb jeder nicht stornierte Deal bei der Bank, mit Kündigung und Sperrfrist wie bisher. Der Grund auf der Karte nennt die Konten, die du dort tatsächlich hast.
- **Ausnahme laut Angebot (`finder/extraktion.py`).** Die Extraktion liefert zwei neue Felder: `neukunde_bezug` („bank" oder „produkt") und `neukunde_hinweis`, die Definition in einem Satz. Schränkt das Angebot ausdrücklich auf das Produkt ein („wer noch kein Girokonto bei uns hat", „auch Bestandskunden mit Depot"), zählen nur Konten derselben Produktfamilie. Sagt der Text nichts, gilt die ganze Bank.
- **Definition im Grund.** Steht ein Fund wegen eines bestehenden Kontos unter „Automatisch abgelehnt" oder „Zu prüfen", hängt die Neukunden-Definition aus dem Angebot am Grund, z. B. „Neukunde laut Angebot: in den letzten 24 Monaten kein Kunde der norisbank".
- **Ohne neue Analyse wirksam.** Die bankweite Regel gilt sofort beim nächsten Lauf für alle noch gelisteten Angebote, weil die Bewertung jedes Mal neu läuft. Die Neukunden-Definition aus dem Text und die Produkt-Ausnahme kennen ältere Funde erst nach „Alle neu analysieren"; bis dahin gelten sie als bankweit.

## 2.77.3

Ein geforderter Kontowechselservice zählt beim Aufwand jetzt 4 Punkte, so viel wie ein Wertpapierkauf.

- **Bisher nur 2 Punkte (`finder/aufwand.py`).** „Kontowechselservice nutzen" lief unter „Geld überweisen". Der Wechselservice zieht aber Daueraufträge, Lastschriften und Gehaltseingang auf das neue Konto um - das muss man nach dem Deal alles wieder zurückholen. Er ist damit deutlich aufwendiger als eine Überweisung.
- **Eigenes Etikett „Kontowechselservice".** Erkannt werden Kontowechsel(-service), Wechselservice/-hilfe/-assistent, Kontoumzug und Umzugsservice. Auf der Karte steht dann „Aufwand ●●●●○ Kontowechselservice", aufgeklappt trägt die Bedingung dasselbe Etikett. Ein Gehaltseingang bleibt mit 5 Punkten die höchste Stufe, auch wenn er über den Wechselservice umzieht.
- **Alternativen wie bisher.** Lässt eine Bedingung die Wahl („Wechselservice nutzen oder 3 Kartenzahlungen"), zählt die einfachere Möglichkeit. Wirkt sofort auf alle vorhandenen Karten, ohne Neuanalyse.

## 2.77.2

Bestehende Konten werden beim KI-Deal-Finder auch dann erkannt, wenn die Kontoart am Deal anders heißt als im Angebot.

- **Ursache (`finder/matching.py`).** Für „Bin ich hier schon Kunde?" verglich die App die Kontoart wörtlich. Ein Deal „Girokonto und Tagesgeldkonto" bei der norisbank passte deshalb nicht zum Angebot „Girokonto" derselben Bank. Das Angebot galt als Neukunden-Deal und stand unter „Vorgeschlagen", obwohl das Konto noch läuft bzw. die Sperrfrist nicht vorbei ist.
- **Vergleich nach Produktfamilie.** Kontoarten zählen jetzt als gleich, wenn sie eine Familie teilen: Girokonto, Tagesgeld, Festgeld, Depot (auch „Wertpapierdepot", „Broker") oder Kreditkarte. „Girokonto und Tagesgeldkonto" passt also zu Girokonto- und zu Tagesgeld-Angeboten. Ein Tagesgeld-Deal macht ein Girokonto-Angebot derselben Bank dagegen weiter nicht zum Bestandskunden-Fall. Kontoarten ohne erkennbare Familie (z. B. „Sparbrief") werden wie bisher wörtlich verglichen.
- **Bestehende Karten.** Der Finder bewertet bei jedem Lauf alle noch gelisteten Angebote neu. Die norisbank-Karte wechselt beim nächsten Lauf („Jetzt suchen" oder der tägliche Lauf) von selbst nach „Automatisch abgelehnt" bzw. „Zu prüfen", ohne neue KI-Analyse.

## 2.77.1

Die Auswahllisten für Bank, Inhaber und Kontoart gehen jetzt auch in der Home-Assistant-App auf Android auf. Bisher erschien beim Antippen nur der Cursor.

- **Ursache.** Die Felder nutzten die eingebaute Vorschlagsliste des Browsers (`<datalist>`). Das WebView, in dem die Home-Assistant-App auf Android die Add-on-Seiten anzeigt, zeichnet zwar den Pfeil, öffnet die Liste aber nie.
- **Eigene Auswahlliste (`templates/base.html`, `static/css/style.css`).** Jedes dieser Felder bekommt jetzt eine eigene Liste, die beim Antippen alle Einträge zeigt und beim Tippen nach dem eingegebenen Text filtert; der Pfeil rechts öffnet und schließt sie. Ein Antippen übernimmt den Eintrag. Freie Eingabe bleibt möglich, z. B. für eine neue Bank. Am PC funktioniert die Liste auch mit Pfeiltasten, Enter und Esc.
- **Überall gleich.** Betrifft „Neues Konto", „Neuer Deal" und „Deal bearbeiten", in jedem Browser - nicht nur auf Android. So sieht die Liste überall gleich aus.

## 2.77.0

Claude kann Kündigungsschreiben jetzt auch direkt in der App speichern, als Entwurf. Das gilt für Briefe, E-Mails und ausgefüllte Bankformulare. Bisher musstest du das von Claude ausgefüllte Formular in der App noch einmal selbst ausfüllen und speichern.

- **Neue Add-on-Option „MCP darf Kündigungsentwürfe speichern"** (`mcp_entwuerfe_speichern`, standardmäßig aus). Ohne sie ist der MCP-Server rein lesend wie bisher, und die neuen Werkzeuge werden gar nicht erst angeboten.
- **`kuendigungsbrief_speichern` (`mcp_server.py`).** Das Werkzeug speichert einen Brief oder eine E-Mail als Entwurf, wahlweise mit dem Text aus dem Kündigungs-Assistenten oder mit einem eigenen Betreff und Text. Es macht dasselbe wie der Knopf in der App und prüft dasselbe: Ein Brief braucht Absenderangaben und die Postanschrift der Bank. Die E-Mail bekommt die Signatur mit Anschrift.
- **`kuendigungsformular_speichern`.** Das Werkzeug füllt das Bankformular aus und speichert es als Entwurf, wie „Ausfüllen" in der Ausfüllhilfe. Claudes Feldwerte merkt sich die App dabei wie deine eigenen Eingaben. Ein Wert, der ohnehin dem Vorschlag entspricht, gilt nicht als eigener, damit er einer späteren Adressänderung folgt. Unbekannte Feldnamen werden abgelehnt, dann wird nichts gespeichert.
- **Bewusst eng gefasst.** Ein noch nicht versendeter Entwurf desselben Kanals wird ersetzt, genau wie in der App. Ein versendetes Schreiben fasst Claude nie an. Als versendet markieren und damit den Deal als gekündigt abhaken bleibt bei dir in der App. Anschrift, IBAN, Bankdaten, Zusatzangaben und alles andere kann Claude auch mit der Option nicht ändern. Grund: Das Speichern eines Entwurfs ist harmlos und lässt sich in der App löschen. Ob wirklich gekündigt wurde, ist dagegen ein Fakt, den nur du bestätigen sollst.

## 2.76.1

„Backup herunterladen" funktioniert jetzt auch in der Home-Assistant-App auf Android. Bisher meldete Android „<Unbenannt> – Fehler bei Download".

- **Ursache.** Die Android-App von Home Assistant lädt Dateien nicht selbst, sondern übergibt sie dem Android-Download-Manager. Der ruft die Adresse noch einmal eigenständig auf, und zwar immer per GET. Der Backup-Knopf ist aber ein POST-Formular, weil er nebenbei eine neue Sicherung anlegt. Diese Adresse lieferte beim GET nichts, daher der Fehler ohne Dateinamen. Alle anderen Downloads der App (Excel-Export, Kündigungsschreiben, Formulare) sind schon GET-Links und waren nicht betroffen.
- **Zwei Schritte statt einem (`routers/backup.py`, `backup.py`).** Der Knopf legt das Backup an, speichert das ZIP kurz im Backup-Ordner (Unterordner `download`, die letzten drei bleiben liegen) und leitet auf eine GET-Adresse weiter, die genau diese Datei ausliefert. Die kann der Download-Manager beliebig oft abrufen, ohne dass dabei eine weitere Sicherung entsteht. Im Browser ändert sich nichts: Die Datei wird heruntergeladen, und die Seite bleibt stehen.
- **Nur abgelegte Backups.** Die neue Adresse liefert ausschließlich ZIPs mit dem festen Namensmuster `praemien-tracker-backup-JJJJMMTT-HHMMSS.zip` aus dem Download-Ordner, keine anderen Dateien.

## 2.76.0

Claude kann über den MCP-Server jetzt auch die Kündigungsdateien selbst lesen und Bankformulare ausfüllen: als Vorschau, ohne dass in der App etwas gespeichert wird. Bisher sah er nur den Text der Schreiben und dass es ein ausgefülltes Formular gibt.

- **Neues Werkzeug `kuendigungsformular` (`mcp_server.py`).** Es liefert das hinterlegte Bankformular eines Deals: Text der Seiten und jedes ausfüllbare Feld mit Name, Typ, Auswahlmöglichkeiten und maximaler Länge. Dazu kommen der Wert, den die App eintragen würde, und welche Angaben dafür fehlen. Grundlage ist dieselbe Logik wie in der Ausfüllhilfe (`kuendigung_formular.feldwerte`).
- **Dateien als Download auf dem MCP-Port.** Gespeicherte Schreiben gibt es als PDF bzw. Word unter `/dateien/schreiben/<id>.pdf` und `.docx`. Das Bankformular gibt es leer unter `/dateien/formular/<deal-id>/leer.pdf` und ausgefüllt unter `.../ausgefuellt.pdf`. Die Werkzeuge nennen die Pfade unter `downloads`. Geschützt ist alles mit demselben Schlüssel wie `/mcp`.
- **Warum Downloads statt Datei im Werkzeug-Ergebnis:** Ein PDF als Base64 im Werkzeug-Ergebnis ist schnell größer als das, was ein MCP-Client wie Claude Code pro Antwort annimmt. Dann käme es abgeschnitten an. Als Download landet die Datei vollständig auf deinem Rechner, und Claude liest sie von dort.
- **Ausfüllen mit eigenen Werten, aber ohne Speichern.** `POST /dateien/formular/<deal-id>/ausgefuellt.pdf` mit JSON `{"feldname": "wert"}` füllt das Formular mit diesen Werten statt der App-Werte, Ankreuzfelder mit `an`/`aus`. Unbekannte Feldnamen werden mit einer Fehlermeldung abgelehnt, statt still ignoriert zu werden. Das ist nur eine Vorschau: Es entsteht kein gespeichertes Schreiben, und die Formular-Eingaben am Deal bleiben unverändert. Der Server ändert weiterhin nichts an deinen Daten. Ein fertiges Formular speicherst du wie bisher in der App.

## 2.75.0

Der MCP-Server liest jetzt auch Kündigungsschreiben und alle Angaben, die man zum Kündigen braucht. So kann Claude bei den Kündigungen helfen: prüfen, was fehlt, Schreiben gegenlesen, an Entwürfe erinnern. Der Server bleibt nur lesend – Claude ändert weiter nichts.

- **Neues Werkzeug `kuendigung_daten` (`mcp_server.py`).** Zu einem Deal oder Konto liefert es dieselbe Sicht wie der Kündigungs-Assistent der App. Es nutzt dafür dieselben Funktionen, damit keine zweite Logik entsteht. Enthalten sind:
  - alle Angaben für die Vorlage im Klartext (voller Name, Anschrift, Geburtsdatum, E-Mail, IBAN samt Prüfsummen-Check, Kontonummer und zusätzliche Angaben der Bank),
  - welche Angaben noch fehlen,
  - Kanal, Empfängeranschrift bzw. -E-Mail, Vorlage und Besonderheiten der Bank,
  - das hinterlegte Bankformular mit den Werten, die eingetragen würden,
  - der fertige Entwurf, sobald nichts mehr fehlt,
  - die bereits gespeicherten Schreiben.
- **Neues Werkzeug `kuendigungsschreiben`.** Es gibt die gespeicherten Schreiben im Wortlaut aus: Empfänger, Absender, Datum, Betreff, Text und Versanddatum. Filtern lässt sich nach Deal oder nur nach noch nicht versendeten Entwürfen. Das ausgefüllte PDF-Formular selbst gibt es nicht heraus, nur dass es existiert.
- **Warum jetzt doch persönliche Daten:** Bisher gab der Server Anschrift, IBAN, Kontonummer und den Text der Schreiben bewusst nicht heraus. Ohne diese Daten kann Claude aber kein Schreiben prüfen und nicht sagen, was für eine Kündigung noch fehlt. Sie kommen deshalb nur über diese beiden Werkzeuge. Alle übrigen Werkzeuge zeigen weiter nur „hinterlegt ja/nein", das Änderungsprotokoll weiter „(verdeckt)". In `deal_details` stehen die Schreiben nun mit ihrer `id`, aber weiter ohne Text.
- **Bitte beachten:** Wer den MCP-Schlüssel kennt, kann damit jetzt auch Anschrift, IBAN und Kontonummern lesen. Der Port gehört weiterhin nur ins Heimnetz.

## 2.74.1

Auf dem Handy ragte die Seite „Vorschläge" seitlich über den Bildschirm hinaus - Karten und Texte wirkten rechts abgeschnitten.

- **Eigentliche Ursache: die Filter-Chips (`static/css/style.css`).** Jeder Chip enthält ein unsichtbares Auswahlfeld. Es hing bisher nicht am Chip, sondern am Seitenrand und ragte deshalb aus der seitlich wischbaren Chip-Zeile („Vorgeschlagen · Zu prüfen · Automatisch abgelehnt …") heraus. Die Seite wurde dadurch so breit wie die ganze Zeile, und man konnte sie seitlich verschieben. Jetzt bleibt das Feld im Chip; die Chip-Zeile lässt sich weiter für sich wischen. Betroffen waren auf schmalen Bildschirmen auch „Deals" und „Zu erledigen", wenn ihre Chip-Zeile breiter als der Bildschirm war.
- **Lange Prämienbeschreibung bricht um (`templates/vorschlaege.html`).** Ein Text wie „Prämie ist personalisiert/zufallsbasiert bestimmt, sichere Garantie 120 € …" stand bisher ohne Umbruch in einer Zeile. Er steht jetzt in einer eigenen Zeile und bricht um. Zusätzlich brechen sehr lange Wörter auf der Vorschlagskarte um, statt über den Rand zu ragen.

## 2.74.0

Zweite Einstufung auf den Vorschlägen: Kontoführungsgebühren, als Punkte von 1 bis 3 unter dem Aufwand.

- **Drei Gebührenstufen.** 1 = kostenlos, 2 = vermeidbar (die Gebühr entfällt bei regelmäßiger Aktivität, z. B. Geldeingang ab 700 € im Monat), 3 = feste Gebühr. Daneben stehen, wenn genannt, der Monatsbetrag und kurz, wodurch die Gebühr entfällt. Ist das Konto nur bis zu einem Alter kostenlos („kostenlos bis 30 Jahre, danach 3,90 €"), gilt es als feste Gebühr mit der Altersgrenze als Hinweis - wegüberweisen lässt sich so eine Gebühr nicht.
- **Kommt aus der KI-Extraktion (`finder/extraktion.py`).** Anders als der Aufwand stehen Gebühren selten als Bedingung im Text, sondern im Fließtext oder Kleingedruckten; Stichwörter in den Bedingungen reichen dafür nicht. Die Extraktion liefert dafür drei neue Felder, die am Vorschlag gespeichert werden (Migration `0029`). Sagt der Text nichts zu Gebühren, steht auf der Karte „Unbekannt".
- **Vorhandene Vorschläge zeigen zunächst „Unbekannt".** Ihre Analyse stammt von vor dieser Version. Mit „Alle neu analysieren" werden die offenen Karten (vorgeschlagen und zu prüfen) neu ausgewertet; das kostet je Fund einen KI-Aufruf. Bewusst kein automatisches Nachholen, damit keine ungefragten API-Kosten entstehen. Neue Funde bekommen die Gebühren sofort.
- **Beim Übernehmen vorausgefüllt (`finder/matching.py`).** Kostenlos trägt am Deal 0 € ein, eine feste Gebühr ihren Monatsbetrag. Bei vermeidbarer oder unbekannter Gebühr bleibt das Feld leer und wird am Deal wie bisher als offene Angabe angemahnt.
- **Auch im MCP-Server.** Die Vorschläge enthalten dort `kontofuehrung`, `kontofuehrung_euro_monat` und `kontofuehrung_hinweis`.

## 2.73.0

Neu: Die Vorschlagskarten zeigen, ob sich das Konto per eID (Online-Ausweisfunktion des Personalausweises) eröffnen lässt oder nur per VideoIdent, PostIdent bzw. in der Filiale - weil Video- und Post-Identifikation deutlich aufwendiger sind.

- **Etikett auf der Karte (`templates/vorschlaege.html`, `finder/matching.py`).** „eID möglich" in Grün oder „Ohne eID: VideoIdent / PostIdent" in Bernstein; der Tooltip nennt alle Verfahren und woher die Angabe stammt. Ist nichts bekannt, erscheint bewusst kein Etikett statt eines geratenen „ohne eID". Status und Ablehnung bleiben unberührt - ein guter Deal mit VideoIdent ist weiter ein Vorschlag, die Abwägung triffst du.
- **Websuche je Bank (`ident_recherche.py`, neue Tabelle `ident_recherchen`, Migration 0028).** In Deal-Beschreibungen steht das Identifikationsverfahren fast nie. Nach jedem Finder-Lauf (täglich und „Jetzt suchen"/„Alle neu analysieren") recherchiert die KI es deshalb per Websuche - bevorzugt auf der Bank-Website - für die Banken offener Vorschläge. Einmal je Bank, gemerkt für 180 Tage, ein fehlgeschlagener Versuch wird nach 7 Tagen wiederholt; höchstens 10 neue Banken pro Lauf, damit die API-Kosten überschaubar bleiben. Ohne API-Key und im Demo-Modus passiert nichts. Ein Fehler der Recherche bricht den Finder-Lauf nicht ab.
- **Angabe im Angebot hat Vorrang (`finder/extraktion.py`).** Nennt der Angebotstext doch einmal ein Verfahren, übernimmt die Extraktion es und die Websuche überschreibt es nicht. Bestehende Karten bekommen das Etikett mit dem nächsten Lauf über die Websuche, ohne erneute Analyse.
- **Auch über den MCP-Server sichtbar (`mcp_server.py`).** Die Vorschläge enthalten jetzt `identifikation` und `identifikation_quelle`.

## 2.72.0

Vorschläge zeigen den Aufwand jetzt als Punkte von 1 bis 5 statt als lange Stichpunktliste. So siehst du auf einen Blick, was ein Deal von dir verlangt.

- **Fünf Aufwandsstufen (`finder/aufwand.py`).** 1 = nur eröffnen (Neukunde sein, online eröffnen, App aktivieren), 2 = Geld überweisen (Mindesteinzahlung, Geldeingang, Dauerauftrag, Einlage, Buchungen), 3 = Karte einsetzen (Kartenzahlungen, Kartenumsatz, Apple Pay), 4 = Wertpapiere kaufen (Aktie/ETF, Sparplan, Trade, Depotübertrag), 5 = Gehaltseingang (Gehalt, Lohn, Rente, BAföG, Einkommen). Gehaltseingang ist die oberste Stufe, weil echtes Einkommen gefordert sein kann - das lässt sich anders als eine Überweisung nicht einfach selbst herstellen.
- **Die aufwendigste Bedingung zählt.** Jede Bedingung wird einzeln eingestuft, die Karte zeigt die höchste Stufe. Nennt eine Bedingung Alternativen („dazu zählen Gehaltseingänge, Kartenzahlungen oder Lastschriften", „z. B. …"), zählt die einfachste davon - etwa bei Sparda BW: drei beliebige Buchungen pro Monat ergeben Stufe 2, nicht 5. Eine Bedingung ohne erkennbares Stichwort gilt als Stufe 1.
- **Fester Code statt KI.** Die Einstufung läuft über Stichwörter im Bedingungstext, wie schon die Gehaltsprüfung in `matching.py`. Sie gilt deshalb sofort für alle vorhandenen Vorschläge, ohne Neuanalyse und ohne API-Kosten.
- **Bedingungen zum Aufklappen (`templates/vorschlaege.html`).** Unter den Punkten steht „N Bedingungen anzeigen". Aufgeklappt trägt jede Bedingung ihre Stufe als kleines Etikett, damit erkennbar ist, welche Auflage den Wert bestimmt. Die Einschätzung („alle erfüllbar", „zu prüfen", „nicht erfüllbar") steht weiter rechts in derselben Zeile. Dasselbe gilt im Vergleich doppelter Funde.

## 2.71.1

Das Add-on-Log ist mit eingeschaltetem MCP-Server wieder vollständig.

- **Logging der Oberfläche nicht mehr stummgeschaltet (`mcp_server.py`).** Beim Start des MCP-Servers richtete uvicorn das Logging für den ganzen Prozess neu ein und setzte es auf „warning" - danach fehlten im Add-on-Log „Application startup complete", die Seitenaufrufe und die Zeilen beim Herunterfahren. Der MCP-Server lässt das Logging jetzt unverändert; seine eigenen Anfragen erscheinen als `POST /mcp` im Log.
- **Lebenszeichen beim Start (`main.py`).** Läuft der MCP-Server, steht im Log „MCP-Server (nur lesend) lauscht auf Port 8001 unter /mcp." - bisher war von außen nicht zu erkennen, ob er gestartet ist.
- **Begrenztes Herunterfahren.** Eine noch offene Verbindung von Claude hält das Stoppen des Add-ons höchstens 3 Sekunden auf. Beim Stoppen unter 2.71.0 stand einmal ein `CancelledError` im Log; nachstellen ließ er sich nicht, und mit vollständigem Log wäre beim nächsten Auftreten auch zu sehen, woher er kommt.

## 2.71.0

Neu: ein MCP-Server, über den Claude den Prämien-Tracker lesen kann - z. B. Claude Code auf deinem Rechner im Heimnetz. Nur lesend und standardmäßig aus.

- **Elf lesende Werkzeuge (`mcp_server.py`).** Übersicht, Deals und Konten suchen, alle Details eines Deals, die Liste „Zu erledigen", Sperrfristen, Statistiken samt Freibeträgen, Vorschläge des KI-Deal-Finders mit Bedingungen und Gründen, Inhaber, bekannte Kündigungswege einer Bank, Änderungsprotokoll und die letzten Finder-Läufe. Status, ToDos und Kennzahlen kommen aus denselben Funktionen wie die Seiten der App - Claude sieht also dasselbe wie du.
- **Nur lesend, ohne persönliche Daten.** Kein Werkzeug ändert etwas. Kontonummern, Anschrift, Geburtsdatum, E-Mail und IBAN gibt der Server nicht heraus, nur ob sie hinterlegt sind; im Änderungsprotokoll stehen sie als „(verdeckt)". Den Text gespeicherter Kündigungsschreiben liefert er nicht, weil darin die IBAN steht.
- **Eigener Port, eigener Schlüssel (`config.yaml`, `main.py`).** Die Oberfläche ist nur über den Home-Assistant-Ingress mit HA-Anmeldung erreichbar, an der sich ein MCP-Client nicht anmelden kann. Der MCP-Server läuft deshalb im selben Prozess auf Port 8001 - der ist im Add-on erst erreichbar, wenn du ihn unter „Netzwerk" freigibst. Er startet nur mit der neuen Option „MCP-Schlüssel (Claude)" (mindestens 16 Zeichen), und jede Anfrage muss ihn als `Authorization: Bearer …` mitschicken. Einrichtung für Claude Code: siehe Dokumentation, Abschnitt „Mit Claude arbeiten".
- **Neue Abhängigkeiten.** `mcp==1.12.4` und `sse-starlette==3.0.3`, passend zu den bereits festgelegten Versionen von FastAPI, Starlette und Pydantic.

## 2.70.0

Neu: alle automatisch abgelehnten Vorschläge auf einmal verwerfen - für den Ablauf „durchsehen, die wenigen Interessanten von Hand übernehmen, den Rest weg".

- **Knopf „Alle N verwerfen" (`templates/vorschlaege.html`).** Steht im aufgeklappten Abschnitt „automatisch abgelehnte anzeigen" oben rechts, mit der aktuellen Anzahl. Ein Bestätigungsfenster fragt vorher nach; danach stehen die Funde unter „Verworfen" und tauchen nicht wieder auf, auch nicht nach einer späteren Neuanalyse.
- **Fester Grund „Automatisch abgelehnt" (`finder/matching.py`).** Wird ohne Rückfrage gesetzt und ist in der Liste der verworfenen Funde zu sehen. Im Verwerfen-Dialog einzelner Karten steht er bewusst nicht zur Auswahl - dort wählst du weiter einen echten Grund. Der Ablehnungsgrund der App („Prämie unter Mindestprämie" usw.) bleibt an jeder Karte erhalten.
- **Nur was du gesehen hast (`routers/vorschlaege.py`).** Verworfen werden genau die Karten, die beim Laden der Seite angezeigt wurden - mit aktiven Filter-Chips also nur die gefilterten. Ein Fund, der zwischen Ansehen und Klicken dazukommt, bleibt stehen. Ebenso unberührt bleibt eine Karte, die inzwischen übernommen wurde oder durch einen Lauf auf „Zu prüfen" gewechselt ist. Bei Funden für mehrere Personen werden alle Personen verworfen.

## 2.69.1

Von dir verworfene oder übernommene Vorschläge tauchen auch nach einer erneuten Analyse nie wieder als neue Karte auf.

- **Lücke aus 2.68.0 geschlossen (`finder/lauf.py`).** Seit 2.68.0 werden alte zwischengespeicherte Funde mit Prämie 0 € einmalig neu analysiert, damit Sachprämien wie „Gratisaktie bis 100 €" erkannt werden. Bestehende Karten werden dabei über einen Inhalts-Hash wiedererkannt, in den auch die Einschätzungen der Bedingungen eingehen. Lieferte die Neuanalyse andere Bedingungen, passte der Hash nicht mehr - und für einen bereits verworfenen Fund wäre eine neue Karte unter „Zu prüfen" entstanden. Jetzt prüft der Lauf vor jeder neuen Karte, ob dieselbe Person den Fund schon verworfen oder übernommen hat, und legt dann nichts an. Automatisch abgelehnte Karten werden wie vorgesehen weiterhin nachgezogen.

## 2.69.0

Der Kündigungs-Assistent füllt jetzt auch das eigene Kündigungsformular einer Bank aus, wenn sie eines verlangt.

- **Formular laden oder hochladen (`kuendigung_formular.py`, `templates/kuendigung_formular.html`).** Im Assistenten führt „Formular laden" zu einer eigenen Seite. Liegt aus der Recherche ein Formular-Link vor, holt „Formular von der Bank laden" das PDF direkt; sonst - oder wenn der Link nur auf eine Webseite zeigt - lässt es sich hochladen. Das Formular wird je Bank+Kontoart gespeichert (neue Tabelle `kuendigung_formulare`, das PDF liegt mit in der Datenbank und damit im Backup) und gilt danach für alle Deals dieser Kombination. Geladen wird nur über https und nie im Demo-Modus.
- **Felder erkennen und zuordnen.** Die App liest die Formularfelder (Text, Checkbox, Radio-Gruppe, Auswahlliste, auch verschachtelte Namen) und ordnet ihnen die gepflegten Angaben zu. Mit API-Key übernimmt das die KI anhand von Feldnamen, Beschriftungen und dem Text des leeren Formulars - wie beim Brief nur mit Platzhaltern, persönliche Daten gehen nicht an die API. Ohne Key ordnet eine Stichwortsuche zu („Vorname", „PLZ", „IBAN", „Ort, Datum", …). Neu berechnet werden dafür Vorname, Nachname, das heutige Datum und „Ort, Datum", weil Formulare das oft getrennt verlangen. Ein unverändert erneut geladenes PDF behält seine Zuordnung und kostet keinen weiteren API-Aufruf.
- **Prüfen, ergänzen, herunterladen.** Jedes Feld steht vorausgefüllt zum Prüfen da; bankspezifische Angaben wie eine Kundennummer werden abgefragt und wie beim Brief am Deal gespeichert. Eine Änderung gilt nur für diesen Deal; ein Feld, das dem Vorschlag entspricht, folgt weiter den gepflegten Daten. Passt eine IBAN in Vierergruppen nicht in ein begrenztes Feld, wird sie ohne Leerzeichen eingetragen. „Ausgefülltes Formular herunterladen" liefert ein weiterhin bearbeitbares PDF und legt es unter „Gespeicherte Schreiben" ab, wo es sich wie Brief und E-Mail als versendet markieren lässt (Migration 0027).
- **Wenn es nicht ausfüllbar ist.** Gescannte PDFs ohne Formularfelder, reine XFA-Formulare und verschlüsselte PDFs lassen sich nicht befüllen. Dann sagt die Seite, warum, bietet das leere Formular zum Herunterladen an und zeigt eine Ausfüllhilfe mit allen bekannten Werten zum Abschreiben.
- **Neue Abhängigkeit `pypdf` (`requirements.txt`).** Reines Python ohne weitere Pakete, läuft damit auch auf armv7. Hybrid-Formulare mit zusätzlicher XFA-Fassung werden beim Ausfüllen auf die normale Fassung reduziert, sonst zeigte Adobe Reader die leere XFA-Fassung an.

## 2.68.0

Prämien ohne festen Geldbetrag - Gratisaktie, ETF-Anteil, Gutschein - werden jetzt erkannt, statt als 0 € automatisch abgelehnt zu werden.

- **Anlass:** Das Trading-212-Angebot „Gratisaktie bis 100 €" stand mit 0,00 € unter „Automatisch abgelehnt" (unter der Mindestprämie). Die KI kannte nur ein Feld „Prämiensumme in Euro"; für eine Aktie mit schwankendem Wert gibt es keinen garantierten Betrag, also trug sie 0 ein.
- **Die KI liest die Prämie ausführlicher aus (`finder/extraktion.py`).** Neben dem sicheren Betrag liefert sie jetzt die Art (Geld oder Sachprämie), bei schwankendem Wert den Höchstwert und eine Kurzbeschreibung („Gratisaktie im Wert von bis zu 100 €"). Eine Sachprämie mit festem Wert („ETF im Wert von 80 €") zählt mit diesem Wert wie eine Geldprämie.
- **Bewertung (`finder/matching.py`).** Liegt der sichere Betrag unter der Mindestprämie, der Höchstwert aber darüber, kommt der Fund auf „Zu prüfen" mit dem Hinweis „Prämie schwankt: …" - ob sich das lohnt, entscheidest du. Liegt auch der Höchstwert darunter, bleibt es bei der Ablehnung.
- **Übernehmen als Deal.** Eingetragen wird der Höchstwert, mit dem Zweck „… - Höchstwert eingetragen, tatsächlichen Wert nach Erhalt anpassen", damit die Summen nicht dauerhaft zu hoch bleiben.
- **Anzeige (`templates/vorschlaege.html`, Migration 0026).** Die Karte zeigt „bis 100,00 €" statt „0,00 €", ein Etikett „Sachprämie" und die Kurzbeschreibung. Dafür hat `deal_vorschlaege` drei neue Spalten: `praemie_art`, `praemie_bis`, `praemie_beschreibung`.
- **Bereits gefundene Angebote (`finder/lauf.py`).** Zwischengespeicherte Funde mit Prämie 0 € aus der Zeit vor dieser Version werden beim nächsten Lauf einmalig neu analysiert - nur diese, alle anderen kommen weiter kostenlos aus dem Zwischenspeicher. Die bestehende Karte wird dabei vollständig nachgezogen statt eine zweite daneben anzulegen; das gilt künftig generell, wenn sich die Bewertung eines unveränderten Fundes ändert.

## 2.67.0

Der Kündigungs-Assistent liefert den Brief jetzt auch als PDF- und Word-Datei, hebt jedes erzeugte Schreiben auf und hakt den Deal beim Versand als gekündigt ab.

- **PDF und Word zum Herunterladen (`kuendigung_dokumente.py`).** Neben „Drucken" gibt es „PDF herunterladen" und „Word herunterladen". Beide setzen den Brief wie die Druckansicht nach DIN 5008 (Anschriftfeld 45 mm von oben, passt ins Fensterkuvert); die Word-Datei lässt sich danach frei weiterbearbeiten. Bisher ging ein PDF nur über den Druckdialog des Browsers - in der Home-Assistant-App am Handy ist der oft gar nicht erreichbar.
- **Ohne neue Abhängigkeit.** Geplant war fpdf2 für das PDF. fpdf2 hängt aber zwingend an Pillow, und für Pillow gibt es keine fertigen Pakete für armv7 - der Add-on-Build hätte es dort aus dem Quelltext übersetzen müssen und wäre im schlanken Basis-Image gescheitert. PDF und Word entstehen deshalb mit der Standardbibliothek: das PDF mit der eingebauten Schrift Helvetica (Umlaute, ß, €, „" und – inklusive, mehrseitig bei langen Texten), die Word-Datei als minimales .docx, das Word und LibreOffice öffnen.
- **Gespeicherte Schreiben (`models.Kuendigungsschreiben`, Migration 0025).** Jeder Download, jeder Druck und „In Mail-App öffnen" legt das Schreiben unter „Gespeicherte Schreiben" ab - als Momentaufnahme mit Absender, Empfänger, Datum und Text. Ein verschicktes Schreiben lässt sich so später genau so erneut herunterladen, auch wenn sich Anschrift oder IBAN inzwischen geändert haben. Pro Kanal (Brief, E-Mail) gibt es einen Entwurf, den jeder weitere Download überschreibt, damit nach einer Korrektur nicht drei fast gleiche Einträge entstehen; ein versendetes Schreiben wird nie mehr verändert.
- **„Als versendet markieren".** Hält das Versanddatum fest (vorbelegt mit heute, änderbar) und setzt den Deal zugleich auf gekündigt, mit dem Kündigungsmonat aus dem Versanddatum. Ein schon eingetragener Monat bleibt stehen - dieselbe Regel wie beim Häkchen im Kündigen-Reiter, die dafür jetzt in einem gemeinsamen Helfer steckt (`helpers.als_gekuendigt_markieren`). Ein Schreiben zu löschen nimmt „gekündigt" nicht zurück: ob gekündigt wurde, ist ein eigener Fakt.
- **Letztes Schreiben auf der Deal-Seite.** Unter Kündigung steht jetzt, welches Schreiben zuletzt erzeugt wurde und ob bzw. wann es versendet ist, mit Link in den Assistenten.
- **Bewusst nicht im Änderungsprotokoll.** Die Schreiben enthalten die IBAN im Klartext und sind selbst schon die Historie; dass der Deal dadurch gekündigt wurde, steht wie jede Deal-Änderung im Protokoll.

## 2.66.1

Ein Angebot, das einen Einkommens-Eingang verlangt (Gehalt, Lohn, Rente, BAföG), landet nicht mehr unter „Vorgeschlagen", sondern unter „Zu prüfen".

- **Anlass:** Die Berliner Sparkasse stand mit „alle erfüllbar" unter „Vorgeschlagen", obwohl eine Bedingung „in drei Monaten jeweils ein Einkommenseingang (Gehalt, Rente, BAföG oder ähnlich)" lautet. Die KI stuft jede Bedingung selbst ein, und ihre Anweisung erlaubte, einen „sonstigen regelmäßigen Geldeingang" als erfüllt zu werten - das „oder ähnlich" hat sie genau so gelesen.
- **Schärfere Anweisung an die KI (`finder/extraktion.py`).** Ein Eingang von Gehalt, Lohn, Rente, BAföG oder sonstigem Einkommen ist nie „erfüllt", auch nicht mit Zusätzen wie „oder ähnlich": eindeutig nur Einkommen ist weiterhin eine Ablehnung, alles Unklare „zu prüfen". Als erfüllt zählt nur ein ausdrücklich beliebiger Geldeingang („Überweisung von einem eigenen Konto genügt"). Wirkt bei neu analysierten Angeboten bzw. nach „Alle neu analysieren".
- **Feste Prüfung zusätzlich zur KI (`finder/matching.py`).** Nennt eine Bedingung Gehalt, Lohn, Einkommen, Rente oder BAföG und hat die KI sie als erfüllt eingestuft, wird sie auf „zu prüfen" gesetzt - bewusst keine automatische Ablehnung, denn ob ein beliebiger Geldeingang genügt, entscheidest du selbst. Verneinungen wie „kein Gehaltseingang nötig" bleiben unberührt, ebenso „lohnt sich". Diese Prüfung läuft auch für bereits analysierte Angebote aus dem Zwischenspeicher, also ohne neue KI-Kosten: Die Sparkasse wechselt beim nächsten Lauf auf „Zu prüfen".
- **Kein Duplikat beim Nachziehen (`finder/lauf.py`).** Ein Vorschlag wird über einen Inhalts-Hash wiedererkannt, in den die Einschätzungen der Bedingungen eingehen. Der Hash bleibt deshalb bei der Einschätzung der KI - so wechselt die bestehende Karte ihren Status, statt dass eine zweite daneben entsteht. Die Einschätzung je Bedingung wird dabei mit nachgezogen, damit die Karte nicht weiter „alle erfüllbar" anzeigt.

## 2.66.0

Neu: ein Kündigungs-Assistent, der aus einem Deal eine fertige Kündigung macht - als E-Mail oder als Brief zum Ausdrucken - und vorher nur nach den Angaben fragt, die dafür noch fehlen.

- **„Kündigung vorbereiten" auf der Deal-Seite und im Reiter Kündigen (`routers/kuendigung.py`, `templates/kuendigung.html`).** Eine Seite in drei Schritten: wie bei dieser Bank gekündigt wird, welche Angaben fehlen, und das fertige Schreiben. Bisher stand dort nur der Kündigungshinweis, das Schreiben selbst musste man jedes Mal von Hand aufsetzen und Kontonummer, Anschrift und IBAN zusammensuchen.
- **KI-Recherche der Anforderungen je Bank und Kontoart (`kuendigung_assistent.py`).** Auf Knopfdruck ermittelt die KI per Websuche Kündigungsweg (Portal, E-Mail, Brief oder eigenes Formular), Postanschrift und Kündigungs-E-Mail, Besonderheiten („Depot muss leer sein") und welche Angaben die Bank verlangt - samt passender Textvorlage. Das Ergebnis wird je Bank+Kontoart gespeichert (neue Tabelle `kuendigung_anforderungen`), weitere Deals derselben Kombination kosten keinen API-Aufruf. Die Recherche läuft bewusst nur auf Knopfdruck, damit die Seite nie auf eine Websuche wartet; eine fehlgeschlagene Neu-Recherche behält das bisherige Ergebnis. Ohne API-Key gilt eine feste Vorlage für eine formlose schriftliche Kündigung, der Assistent funktioniert also auch ohne KI.
- **Keine persönlichen Daten an die KI.** Die KI bekommt nur Bank, Kontoart und den Kündigungshinweis und schreibt ausschließlich Platzhalter wie `{name}`, `{iban}` oder `{kundennummer}`. Die echten Werte setzt erst die App ein. So verlassen Anschrift und IBAN Home Assistant nicht, und die KI kann keine Kontonummer erfinden: Was nicht gepflegt ist, bleibt eine sichtbare Lücke und wird abgefragt. Nennt die KI einen Platzhalter, den sie nicht als Zusatzfeld aufgeführt hat, fragt die App trotzdem danach, statt ihn ungefüllt ins Schreiben zu setzen.
- **Rückfragen werden dort gespeichert, wo sie hingehören.** Name, Anschrift, Geburtsdatum, E-Mail und IBAN am Inhaber (gelten damit für alle Deals dieser Person), Postanschrift und Kündigungs-E-Mail an der Bank (für alle Deals bei dieser Bank), Kontonummer, Kündigungstermin und bankspezifische Angaben am Deal. Recherchierte Empfängerdaten sind als „aus der Recherche, bitte prüfen" markiert, bis sie gespeichert sind. Der kurze Anzeigename des Inhabers („Max") zählt nicht als vollständiger Name, steht aber als Startwert im Feld.
- **E-Mail und Brief aus demselben Text.** Betreff und Text sind vor dem Versand noch anpassbar. „In Mail-App öffnen" übergibt Empfänger, Betreff und Text samt Absender an das Mailprogramm; „Text kopieren" funktioniert auch ohne HTTPS im lokalen Netz. „Brief zum Drucken öffnen" setzt einen Brief nach DIN 5008 (Anschrift passt ins Fensterkuvert), der sich drucken oder im Druckdialog als PDF speichern lässt (`templates/kuendigung_brief.html`).
- **Absenderdaten unter Mehr → Inhaber (`routers/inhaber.py`, `templates/inhaber.html`).** Je Person aufklappbar „Anschrift & Bankverbindung". Die IBAN wird ohne Leerzeichen gespeichert, in Vierergruppen angezeigt und per Prüfsumme auf Tippfehler geprüft.
- **IBAN im Änderungsprotokoll nur maskiert (`protokoll.py`, `iban.py`).** Sonst läge jede je gepflegte IBAN dauerhaft im Klartext im Protokoll, auch nachdem sie geändert wurde. Dass sie sich geändert hat, bleibt sichtbar (`DE89 … 3000`).
- **Migration 0024.** Neue, leere Spalten an Inhaber, Bank und Deal sowie die neue Tabelle - bestehende Daten bleiben unverändert. Der Demo-Modus bringt für Max Mustermann und die Musterbank Beispieldaten mit, damit sich der Assistent vollständig vorführen lässt; recherchiert wird im Demo-Modus nie.

## 2.65.0

Neu: Konten ohne Prämie. Ein Konto, das du anderweitig eröffnet hast, lässt sich jetzt bis zur Kündigung mitverfolgen - mit Kündigungshinweis, Sperrfristen und Kündigen-Erinnerung, aber ohne Prämien, Bedingungen und Pflichtfelder.

- **Eigene Art statt eigener Tabelle (`models.py`, Migration 0023).** Neue Spalte `deals.art` mit den Werten „deal" (Standard, alle bestehenden Einträge) und „konto". Ein Konto ist technisch ein Deal mit diesem Kennzeichen - dadurch gelten Kündigen-Reiter, Sperrfristen, der nächtliche Kündigungshinweis-Batch und der „bereits Kunde"-Abgleich des KI-Deal-Finders ohne zweiten Codepfad auch für Konten. Der Deal-Finder schlägt dir damit keine Neukunden-Prämie mehr bei einer Bank vor, bei der du bereits ein Konto führst.
- **Nur drei Status (`derived.status`).** Ein Konto steht sofort auf „Kündigen", nach dem Abhaken auf „Bestätigung warten", danach auf „Abgeschlossen". Bedingungen, Prämien und eine Sperrfrist („Kündbar ab") gibt es dort nicht - ohne diese Abkürzung wäre ein Konto mangels Prämie dauerhaft in „Auf Prämie warten" hängen geblieben.
- **Keine Erinnerungen (`derived.offene_felder`, `derived.pruefpunkte`).** Konten erscheinen weder unter „Deal pflegen" noch unter „Zu prüfen". Damit ein gekündigtes Konto trotzdem nicht aus den Sperrfristen fällt, setzt das Speichern mit „Gekündigt" den laufenden Monat, wenn keiner eingetragen ist - wie schon das Abhaken im Kündigen-Reiter.
- **Anlegen über „+ Konto" (`templates/konto_neu.html`, `routers/deals.py`).** Nur Bank, Inhaber und Kontoart - mehr braucht der Batch für die Recherche des Kündigungswegs nicht. Optional lassen sich danach Kontoführungsgebühren, Freistellungsauftrag (zählt in die Freibetrag-Summe je Inhaber mit), Kontonummer, Kommentar und Aufgaben ergänzen; alles andere ist auf Ansicht und Bearbeiten-Seite ausgeblendet. „+ Neuer Deal" heißt jetzt kurz „+ Deal", damit beide Knöpfe am Handy in eine Zeile passen.
- **Überall erkennbar.** In der Deals-Liste tragen Konten ein graues Etikett „Konto" und statt „0,00 €" ihre Gebühr, die Fortschrittsleiste der Deal-Pipeline entfällt. Ein Filter-Chip „Alle / Deals / Konten" erscheint, sobald es Konten gibt. In den Reitern „Kündigen" und „Bestätigung warten" trägt jeder Eintrag ein Etikett „Deal" (grün) oder „Konto" (grau). Der Excel-Export hat eine neue Spalte „Art", der JSON-Import ein optionales Feld `art`.
- **Eingaben mit Vorschlagsliste im dunklen Design (`static/css/style.css`).** Die Felder Bank, Inhaber und Kontoart waren dort weiße Kästen, weil sie ohne `type`-Attribut keinem Eingabe-Stil zugeordnet waren - betraf auch das Anlegen und Bearbeiten von Deals.

## 2.64.1

Push-Benachrichtigungen kommen wieder auf dem Handy an, auch wenn bei „Benachrichtigungsgeräte" der Name des Notify-Dienstes eingetragen ist.

- **„mobile_app_sm_g990b" wird als „sm_g990b" verstanden (`config.py`).** Das Skript `script.benachrichtigung_senden` vergleicht die Zielgeräte nur mit der nackten Geräte-Kennung. Stand in der Add-on-Option stattdessen der Dienstname mit Präfix `mobile_app_` (oder `notify.mobile_app_`), griff keine der Geräte-Bedingungen: Das Skript lief fehlerfrei durch, schrieb die Nachricht aber nur ins Logbuch und schickte nichts ans Handy - ohne jede Fehlermeldung. Genau so sind die Meldungen der letzten Tage („2 zu prüfen") verloren gegangen. Beide Präfixe werden jetzt abgeschnitten, Groß-/Kleinschreibung spielt keine Rolle mehr.

## 2.64.0

Alle Filter der App funktionieren jetzt wie die in der Deals-Liste: antippbare Chips, die sofort filtern.

- **„Zu erledigen": Quelle, Feld und Zeitraum als Chips (`templates/todos.html`).** Die drei Filter waren bisher Auswahlmenüs zum Aufklappen, mit „Filtern"- und „Zurücksetzen"-Knopf daneben. Jetzt steht jede Option als Chip unter den Reitern, der gewählte ist grün mit Häkchen. Weil hier immer genau eine Option gilt, gibt es jeweils einen Chip „Alle Quellen" bzw. „Alle Felder" - er ersetzt den Zurücksetzen-Knopf. Diese Zeilen brechen um, statt seitlich zu scrollen: mit nur einer Auswahl soll sie nie außerhalb des Bildschirms liegen. Welcher Filter in welchem Reiter erscheint, bleibt unverändert.
- **Vorschläge: Quelle, Typ und Status als Chips (`templates/vorschlaege.html`).** Auch hier entfallen die drei Auswahlmenüs samt „Filtern"-Knopf. Die Status-Chips tragen die Anzahl der Vorschläge und ersetzen damit die bisherige Zählerzeile („2 vorgeschlagen · 1 zu prüfen …") - bisher standen Zähler und Status-Filter doppelt übereinander. Anders als in der Deals-Liste bleiben dort auch Status mit 0 stehen, weil die Zeile zugleich die Übersicht der Seite ist. Ein Tipp auf einen Status-Chip ergänzt die Auswahl jetzt, statt wie der frühere Zähler-Link alle anderen Status-Filter zu ersetzen.
- **Ein gemeinsamer Baustein (`templates/_filter_chips.html`).** Deals, Zu erledigen und Vorschläge verwenden dasselbe Chip-Makro, damit alle Filter gleich aussehen und sich gleich verhalten. Die nicht mehr genutzten Stile der alten Auswahlmenüs und der Zählerzeile sind aus `static/css/style.css` entfernt.

## 2.63.0

Die Filter der Deals-Liste sind jetzt Chips, die beim Antippen sofort filtern - kein Aufklappen, kein Wegklicken, kein „Filtern"-Knopf mehr.

- **Chips statt Dropdowns (`templates/deals_list.html`, `static/css/style.css`).** Bisher öffneten „Inhaber" und „Status" je ein Auswahlmenü, das nach dem Ankreuzen offen blieb und die Liste verdeckte; erst nach dem Wegklicken und einem Tipp auf „Filtern" wurde gefiltert. Jetzt stehen Inhaber und Status als zwei Zeilen antippbarer Chips über der Liste, jeder Tipp lädt die gefilterte Liste sofort. Die Bank-Suche startet mit Enter, das × im Suchfeld leert sie wieder.
- **Trefferzahl an jedem Chip (`routers/deals.py`).** Die Zahl zeigt, wie viele Deals man mit diesem Chip bekommt - gezählt mit allen anderen gesetzten Filtern, nur ohne den eigenen. Status ohne Deals werden ausgeblendet, solange sie nicht selbst ausgewählt sind; so bleibt die Zeile kurz.
- **Gewählte Chips stehen vorne.** Am Handy sind die Chip-Zeilen seitlich wischbar statt mehrzeilig, damit die Liste nicht unter den Bildschirmrand rutscht. Ausgewählte Chips sind grün mit Häkchen und rücken an den Anfang ihrer Zeile - ein aktiver Filter liegt so nie unsichtbar außerhalb des Bildschirms. Ab Tablet-Breite brechen die Chips stattdessen um.
- **Zurücksetzen und Trefferzahl in einer Zeile.** Ist ein Filter aktiv, steht unter der Suche „2 Deals · Filter zurücksetzen" statt eines eigenen Knopfs.
- **Bewusst nur die Deals-Liste.** Die Filter im Reiter „Zu erledigen" (Quelle, Feld, Zeitraum) bleiben Auswahlmenüs; dort wird ohnehin schon beim Antippen gefiltert.

## 2.62.1

Im Reiter „Bedingungen" führt jetzt jeder Eintrag zur Deal-Seite - auch wenn mehrere Bedingungen offen sind.

- **Ein Aufbau für eine und für mehrere offene Bedingungen (`templates/todos.html`).** Bisher war der Text nur bei genau einer offenen Bedingung ein Link zum Deal; bei mehreren öffnete er stattdessen den Abhak-Dialog, und es gab von dort keinen Weg zur Deal-Seite. Jetzt ist der Titel immer der Deal (Bank · Kontoart · Inhaber) und immer ein Link, darunter stehen die offenen Bedingungen selbst - bei mehreren alle mit Namen statt nur „3 Bedingungen offen".
- **Abhaken bei mehreren über einen eigenen Knopf.** Wie „Pflegen" im Reiter „Deal pflegen" öffnet „Abhaken" den bekannten Dialog. Bei genau einer Bedingung bleibt das Häkchen links wie bisher.
- **Anzahl statt leerem Kästchen (`static/css/style.css`).** Bei mehreren Bedingungen stand links bisher ein leeres Kästchen, das wie ein Häkchen aussah, aber nicht reagierte. Dort steht jetzt die Anzahl der offenen Bedingungen. Alle auf einmal per Häkchen abzuhaken ist bewusst nicht vorgesehen - zu leicht passiert das versehentlich.

## 2.62.0

Abgebrochene (stornierte) Deals heißen jetzt auch so: ihr Status lautet „Abgebrochen" statt „Abgeschlossen".

- **Neuer Endstatus „Abgebrochen" (`derived.status`).** Bisher landete ein über „Deal abbrechen (stornieren)" beendeter Deal im selben Status wie ein regulär gekündigter mit bestätigter Kündigung. In der Liste, auf der Detailseite und in den Statistiken war damit nicht mehr zu erkennen, ob ein Deal sauber durchgelaufen ist oder nie zustande kam. Beide Zustände bleiben terminal und werden weiterhin vor allem anderen geprüft - es ändert sich nur, welcher der beiden angezeigt wird.
- **Eigener Filter, eigene Statistik-Zeile, eigener Chip.** „Abgebrochen" steht als zusätzliche Auswahl im Status-Filter der Deals-Liste, als eigene Zeile in der Pipeline der Statistiken (Link auf `deals?status=abgebrochen`) und bekommt einen grauen Chip, damit er sich vom grünen „Abgeschlossen" abhebt - auch im Protokoll-Archiv-Schnappschuss.
- **Die Fortschrittsleiste bleibt gleich lang.** „Abgebrochen" ist kein weiterer Schritt nach „Abgeschlossen", sondern ein anderes Ende derselben Pipeline; ein abgebrochener Deal füllt die Leiste deshalb genauso komplett, statt allen Deals einen zusätzlichen Punkt anzuhängen.
- **Verhalten sonst unverändert.** Wie bisher mahnt „Deal pflegen" bei abgebrochenen Deals nichts mehr an, der Stornieren-Knopf wird ausgeblendet und der Deal erscheint nicht in den Sperrfristen.

## 2.61.1

Die Deals-Tabelle scrollt nicht mehr seitwärts - alle Spalten stehen gleichzeitig im Bild.

- **Zellen brechen um, statt die Tabelle über den Rand zu schieben (`static/css/style.css`, `templates/deals_list.html`).** Die geteilte Tabellen-Basis setzt in jeder Zelle `white-space: nowrap`. Bei langen Bank- und Kontonamen („BW-Bank (Baden-Württembergische Bank)", „Kreditkarte (Mastercard Gold)") wurde die Tabelle dadurch breiter als ihre Karte, und der Wrapper schob sie in einen waagerechten Scrollbalken - ausgerechnet die Bank, die Spalte, nach der man sucht, stand dann links halb abgeschnitten. In der Deals-Tabelle darf jetzt umbrochen werden; Beträge und das Kündigungsdatum bleiben über eine eigene Spaltenklasse einzeilig, weil umbrochene Zahlen schwerer zu lesen sind. Nachgemessen im Browser: von 860px (dort schaltet die Ansicht auf Karten um) bis 1600px entsteht kein Scrollbalken mehr.
- **Der Status-Chip darf in der Tabelle umbrechen (`static/css/style.css`).** Er trägt sonst überall `nowrap` und hätte als längstes Label („Prämienauszahlung prüfen") allein die Spaltenbreite vorgegeben. Innerhalb des Chips wird nur an Leerzeichen getrennt, nicht mitten im Wort.
- **Bewusst nur die Deals-Tabelle.** Protokoll und Statistiken teilen sich zwar die Basisklasse, haben aber andere Spalten und andere Inhalte - sie bleiben unverändert.

## 2.61.0

Auf Tablet und Rechner steht die Navigation jetzt genauso unten wie am Handy, und gekündigte Deals verlangen keine Kontoführungsgebühr mehr.

- **Die vier Hauptreiter stehen auf jeder Bildschirmbreite unten (`templates/base.html`, `static/css/style.css`).** Ab 720px Breite gab es bisher stattdessen eine Pill-Navigation oben in der Kopfzeile, während die Tabbar ausgeblendet wurde - dieselben vier Ziele an zwei verschiedenen Stellen, je nach Gerät. Die obere Leiste entfällt ersatzlos, die Tabbar bleibt überall; ihr Inhalt bleibt wie bisher auf Handy-Breite zentriert. Der Platz für die fixe Fußzeile bleibt damit auf jeder Breite frei (die Sonderregel, die ihn ab 720px wieder wegnahm, ist ebenfalls weg).
- **Gekündigte und stornierte Deals verlangen keine Kontoführungsgebühr mehr (`derived.offene_felder`).** Bisher wurde die Angabe auch dort noch angemahnt. Ab der Kündigung ist sie gegenstandslos: das Konto läuft aus, und der Betrag ändert an keiner Entscheidung mehr etwas - dieselbe Regel, die schon für die Zugangsdaten gilt. Bereits erfasste Beträge bleiben selbstverständlich stehen und werden weiterhin angezeigt.

## 2.60.0

Neues Feld Kontoführungsgebühren: für jeden Deal zu erfassen, und im Kündigen-Reiter rot hervorgehoben, sobald laufend Kosten anfallen.

- **Neue Spalte `deals.kontofuehrungsgebuehren` (Migration 0022, `models.py`).** Die monatliche Gebühr in Euro. Bewusst NULL-fähig **ohne** Default: NULL heißt „noch nicht erfasst" und wird als Lücke angemahnt, 0 heißt „kostenlos" und ist eine vollwertige Angabe. Ein Default von 0 würde beides vermischen - bestehende Deals sähen nach dem Update aus, als wären sie längst geprüft worden.
- **Pflichtangabe für jeden Deal (`derived.offene_felder`).** Fehlt die Gebühr, erscheint der Deal unter „Deal pflegen", genau wie bei fehlender Kontonummer; im Pflegen-Dialog gibt es dafür ein Eingabefeld mit dem Platzhalter „0 = kostenlos" und wie bei den anderen Feldern ein × für „nicht nötig". Anders als die Zugangsdaten wird die Angabe auch bei einem bereits gekündigten Deal verlangt: die Gebühr läuft bis zur bestätigten Schließung weiter und bleibt bis zuletzt die Gegenrechnung zur Prämie.
- **Rote Hervorhebung im Kündigen-Reiter (`templates/todos.html`, `derived.kostet_gebuehren`).** Liegt die Gebühr über 0, steht an der Kündigen-Zeile ein rot gefülltes „kostet 4,90 € mtl." - das ist dort das eigentliche Argument: jeder Monat, den das Konto noch offen steht, frisst die Prämie weiter auf. Eine **nicht erfasste** Gebühr wird bewusst nicht rot angezeigt: eine Vermutung ist kein Fakt, und die Lücke mahnt ohnehin schon „Deal pflegen" an.
- **Überall mitgeführt.** Das Feld steht auf der Bearbeiten-Seite (neben der Kontonummer), auf der Deal-Detailseite und im Protokoll-Archiv-Schnappschuss, lässt sich im Feld-Filter des Reiters „Zu erledigen" gezielt auswählen, wird in den Excel-Export aufgenommen und ist Teil von `DealImport` - ohne das ginge es beim Einspielen eines Backups verloren.

## 2.59.0

Manuelle Aufgaben lassen sich jetzt bearbeiten - bisher blieb bei einem Tippfehler oder einer falschen Frist nur Löschen und neu anlegen.

- **Bearbeiten-Dialog je Aufgabe (`routers/todos.py`, `templates/todos.html`).** Ein Stift am rechten Rand jeder manuellen Aufgabe öffnet einen Dialog mit Beschreibung, Deal, Frist und Wiederholung - dieselben vier Felder wie beim Anlegen, vorbelegt mit dem aktuellen Stand. Die Aufgabe lässt sich damit auch nachträglich auf „monatlich" umstellen, was bisher nur beim Anlegen ging.
- **Löschen jetzt auch für offene Aufgaben (`templates/todos.html`).** Der Löschen-Knopf gab es bislang nur unter „Erledigte Aufgaben" - eine versehentlich angelegte offene Aufgabe musste erst abgehakt werden, um sie loszuwerden. Er steht jetzt zusätzlich im Bearbeiten-Dialog, abgesetzt unter „Abbrechen/Speichern", damit er nicht versehentlich getroffen wird. Der Endpunkt dahinter ist der bestehende.
- **Ein bereits angelegter Folgetermin bleibt unverändert (`routers/todos.py`).** Wird eine schon abgehakte monatliche Aufgabe nachträglich geändert, ist ihr Nachfolger aus dem damaligen Stand hervorgegangen und würde sonst rückwirkend umgeschrieben. Geändert wird ausschließlich die bearbeitete Zeile; die nächste Wiederholung rechnet ohnehin mit den neuen Angaben. Der Dialog sagt das auch dazu.
- **Nach dem Speichern bleibt die Aufgabe sichtbar (`routers/todos.py`).** Bekommt eine Aufgabe ein Datum in der Zukunft, fällt sie aus der Voreinstellung „aktuell fällig" heraus - sie wäre nach dem Speichern schlicht verschwunden, als hätte man sie gelöscht. In diesem Fall schaltet die Liste auf „Alle" um, sodass die eben bearbeitete Aufgabe sichtbar bleibt. Ein bewusst gesetzter Filter bleibt unangetastet. Dasselbe gilt jetzt beim Anlegen einer Aufgabe mit späterer Frist.
- **Leere Beschreibung ändert nichts (`routers/todos.py`).** Das Formular verlangt sie ohnehin; kommt sie dennoch leer an, bleibt der bisherige Text stehen, statt eine Aufgabe ohne Text zu hinterlassen.

## 2.58.0

Manuelle Aufgaben lassen sich monatlich wiederholen, und der Reiter trennt jetzt, was jetzt ansteht und was erst später.

- **Neue Wiederholungsart „monatlich" (`models.Aufgabe`, Migration 0021, `routers/todos.py`).** Beim Anlegen einer Aufgabe steht neben Deal und Frist jetzt „Wiederholung: Einmalig / Monatlich". Eine monatliche Aufgabe verschiebt beim Abhaken nicht ihr eigenes Datum, sondern legt eine neue Zeile für den Folgemonat an - die abgehakte bleibt als Fakt bestehen und steht wie bisher unter „Erledigte Aufgaben". Das Datum bleibt dabei auf demselben Tag im Monat („immer zum Ersten" bleibt der Erste), auch wenn spät abgehakt wird; ist die Aufgabe lange liegen geblieben, werden so viele Monate addiert, bis der Folgetermin in der Zukunft liegt - sonst wäre er im selben Moment wieder überfällig. Ohne eigene Frist ist der heutige Tag der Anker, denn ohne Datum gäbe es keinen nächsten Termin.
- **Der Rückweg räumt mit auf (`routers/todos.py`, neue Spalte `aufgaben.vorgaenger_id`).** Wird eine erledigte Aufgabe wieder geöffnet, war das Abhaken ein Versehen - dann verschwindet auch der dabei erzeugte Folgetermin, sofern er noch offen ist. Ist er selbst schon abgehakt, gehört er zur Historie und bleibt stehen. Dasselbe beim Löschen: ein noch offener Folgetermin würde sonst als verwaiste Zeile weiterleben.
- **Zeitraum-Filter im Reiter „Manuelle Aufgaben" (`routers/todos.py`, `templates/todos.html`).** Drei Einstellungen: „Aktuell fällig" (Voreinstellung), „Später fällig", „Alle". Voreinstellung ist bewusst „aktuell": eine Aufgabe, die erst in drei Wochen ansteht, ist nichts, was heute zu erledigen wäre - mit monatlichen Aufgaben würde die Liste sonst dauerhaft Termine zeigen, die noch gar nicht dran sind. Ohne Frist oder überfällig zählt als „aktuell".
- **Spätere Aufgaben zählen nicht zu „Jetzt dran" (`derived.Todo.zukuenftig`, `routers/overview.py`).** Dieselbe Regel, die für zukünftige Kündigungstermine schon galt (`derived.deal_todos`): was noch nicht fällig ist, steht nicht unter den Aufgaben für heute. Unter „Statistiken" bekommen sie dafür eine eigene Zeile „Aufgaben mit späterem Termin", damit die Zahl nirgends verloren geht und die Startseite denselben Stand zeigt wie die Statistik.
- **Nebenbei behoben: Löschen eines Deals mit einer monatlichen Aufgabe (`models.Aufgabe`).** Vorgänger und Nachfolger hängen am selben Deal und wären beim Löschen in beliebiger Reihenfolge entfernt worden - der Fremdschlüssel des Nachfolgers auf seinen Vorgänger hätte das abgelehnt (SQLite-Fehler statt Seite). Eine ausdrückliche, sonst ungenutzte Gegenbeziehung macht die Abhängigkeit für SQLAlchemy sichtbar, sodass zuerst der Verweis gelöst und dann gelöscht wird.

## 2.57.0

**An den Budget-Tracker werden nur noch Bank-Prämien gemeldet; bereits übermittelte Spartanien-Einträge räumt das Add-on dort selbst wieder ab.**

- **Quellen-Filter beim Melden (`auszahlungs_sync.py`).** `_vorkommen_payload()` liefert für jede Prämie mit `quelle != "bank"` jetzt `None`. Bisher wanderte jede Prämie mit erwartetem Auszahlungsmonat als Forecast-Eintrag in den Topf „Sonderausgaben" – auch die von Spartanien. Das Portal zahlt aber auf einem anderen Weg aus und nicht auf das Konto, das der Budget-Tracker führt: Dessen Prognose sagte damit Geldeingänge vorher, die auf diesem Konto nie ankommen, und wies den künftigen Kontostand entsprechend zu hoch aus. Für Bank-Prämien ändert sich nichts, ebenso wenig an den übrigen Bedingungen (bereits erhalten oder kein erwarteter Monat → kein Eintrag).
- **Aufräumen ohne Handarbeit.** Ein `None`-Payload löst schon immer ein `loeschen`-Ereignis aus. Weil `sende_alle_aktuellen()` bei jedem Add-on-Start den Stand *jeder* Prämie meldet (siehe `main.py`), verschwinden die vor dieser Version übermittelten Spartanien-Einträge im Budget-Tracker beim ersten Start dieser Version von selbst – niemand muss sie dort einzeln suchen und löschen.
- **Ein bereits real verbuchter Eintrag bleibt erhalten.** Hat der Budget-Tracker ein Vorkommen schon mit einer echten Buchung oder Topf-Umbuchung verknüpft, löscht er es auf ein `loeschen` hin nicht, sondern kappt nur die Herkunft (`praemien_sync.py: _loeschen`, „entkoppelt"). Das ist dort die bestehende Regel für alles, was bereits Fakt ist – ein tatsächlich geflossener Betrag darf nicht rückwirkend aus der Historie verschwinden, nur weil die Quelle ihn nicht mehr meldet.
- **Randfall Quellenwechsel.** Wird eine Prämie nachträglich von „bank" auf „spartanien" umgestellt, zieht die Änderung den zuvor angelegten Forecast-Eintrag ebenfalls zurück.

## 2.56.1

**Eigenes Icon in der Home-Assistant-Seitenleiste.** Prämien-Tracker und Budget-Tracker waren dort beide auf `mdi:cash-multiple` eingestellt und dadurch nicht auf einen Blick unterscheidbar. Die Seitenleiste zeigt für Add-ons ausschließlich benannte Material-Design-Icons (`panel_icon` in `config.yaml`), kein eigenes Bild – deshalb jetzt `mdi:medal-outline` (Medaille), das dem eigenen App-Icon (Medaille mit Stern) sehr nahekommt und sich klar vom Sparschwein des Budget-Trackers unterscheidet.

## 2.56.0

Der KI-Deal-Finder erkennt reine Geschäftskunden-Angebote und lehnt sie automatisch ab.

- **Neues Extraktionsfeld `nur_geschaeftskunden` (`finder/extraktion.py`).** Die KI beurteilt zusätzlich die Zielgruppe des Angebots: true nur bei einem ausdrücklich reinen Firmenkundenangebot (Geschäftskonto, Businesskonto, Firmendepot oder ein Angebot nur für Gewerbetreibende, Selbstständige und Freiberufler in dieser Eigenschaft). Ein Angebot, das Privatpersonen offensteht, bleibt false - auch dann, wenn Selbstständige es ebenfalls nutzen dürfen. Im Zweifel false, wie schon bei `fuer_kinder`: lieber vorschlagen als stillschweigend ausschließen.
- **Harte Ablehnung statt „zu prüfen" (`finder/matching.py`).** Ein Geschäftskonto lässt sich privat gar nicht eröffnen - anders als bei einer unklar formulierten Bedingung gibt es hier nichts abzuwägen. Der Fund landet mit dem Grund „Angebot richtet sich nur an Geschäftskunden." unter „Abgelehnt" und bleibt dort nachvollziehbar sichtbar, statt spurlos zu verschwinden. Mehrere Ausschlussgründe (z.B. zusätzlich unter der Mindestprämie) stehen weiterhin nebeneinander auf der Karte.
- **Das Feld geht bewusst nicht in den Inhalts-Hash ein (`finder/matching.py`).** Erkennt ein späterer Lauf ein bereits vorgeschlagenes Angebot als Firmenkundenangebot, wird die bestehende Karte auf „abgelehnt" nachgezogen (siehe `finder/lauf.py`); mit einem abweichenden Hash entstünde stattdessen eine zweite Karte zum selben Angebot.
- **Bereits zwischengespeicherte Extraktionen bleiben gültig.** Das Feld ist optional mit Default false, alte Einträge in `finder_funde.extraktion_json` werden dadurch nicht ungültig. Sie werden allerdings auch nicht neu beurteilt, solange der Cache greift - wer die Zielgruppe für bestehende Funde nachziehen will, nutzt „Alle neu analysieren".

## 2.55.0

Die Startseite zeigt jetzt zuerst, wo tatsächlich etwas zu tun ist - statt vierzehn gleichrangiger Zähler in vier gleich aussehenden Kacheln.

- **„Jetzt dran" als Aufgabenliste ganz oben (`routers/overview.py`, `templates/overview.html`).** Die bisherigen Kacheln (Pipeline, Aufgaben & Pflege, Vorschläge) zeigten 14 Zahlen in einheitlicher Größe und Farbigkeit. Ob hinter einer Zahl eigene Arbeit steckte oder nur ein Wartezustand, war nicht zu erkennen, und jede Zahl musste erst angetippt werden. Jetzt steht oben eine Liste der Dinge, bei denen der Nutzer selbst handeln muss - je Zeile Klartext-Titel, ein betroffener Deal namentlich und ein Link direkt in den passenden ToDo-Reiter. Kategorien ohne offene Punkte erscheinen gar nicht mehr.
- **Überfälliges wird als solches benannt und steht vorn (`routers/overview.py`).** Verstrichene Fristen waren einer Zahl bisher nicht anzusehen. Zeilen mit überfälligen Posten werden nach oben sortiert, bekommen eine gefüllte rote Zahl und einen „überfällig"-Chip; die Karte selbst zeigt nur dann einen roten Rand, wenn wirklich etwas überfällig ist.
- **Neue Zeile „Prämie nicht gekommen" (`routers/overview.py`).** Eine überfällige Prämie, deren nächster Prüftermin noch in der Zukunft liegt, blieb in der Kategorie „Auf Prämie warten" - und damit in einem Bereich, den man beim Überfliegen überspringt. Genau diese Fälle werden jetzt herausgezogen und ganz oben als Aufgabe („bei der Bank nachhaken") gezeigt; die übrigen, noch nicht überfälligen Prämien bleiben in der Statistik-Zeile „Auf Prämie warten".
- **Geld-Kachel flach und unterhalb der Aufgaben (`templates/overview.html`, `static/css/style.css`).** Die Summe ist das Ergebnis der Arbeit, keine Aufgabe. Als höchstes Element ganz oben zog sie den Blick auf sich, bevor überhaupt zu sehen war, ob etwas ansteht. Sie steht jetzt einzeilig unter „Jetzt dran".
- **Stammdatenpflege gedämpft (`templates/overview.html`).** „Deals pflegen" ist häufig die größte Zahl der Seite, aber nie dringend - es bekommt eine eigene ruhige Zeile mit dem Zusatz „wenn du Zeit hast", unterhalb der Geld-Kachel.
- **Sämtliche reinen Zählungen ziehen auf die Statistikseite um (`routers/statistiken.py`, `templates/statistiken.html`).** Deals je Status (alle sieben, mit vollem Label statt der gekürzten Kachelbeschriftung und beim Wartezustand mit dem Datum, ab wann gekündigt werden kann), offene Punkte (manuelle Aufgaben, Deals pflegen, zu prüfen) und Vorschläge nach Status stehen jetzt unter „Statistiken" - jede Zeile verlinkt dorthin, wo die zugehörigen Deals stehen. Dazu eine Kopfzeile mit Prämien gesamt/erhalten/offen und der Deal-Anzahl. Die Startseite selbst zeigt keine Zustandszähler mehr, nur noch zwei Textlinks („Alle N Deals", „Alle Zahlen unter Statistiken"). Eine Zahl sagt nicht, ob etwas zu tun ist - genau daran krankte die alte Übersicht; verloren geht durch den Umzug keine einzige.
- **Ausdrücklicher Leerzustand (`templates/overview.html`).** Steht nichts an, sagt die Seite „Nichts zu tun", statt eine Reihe Nullen zu zeigen.
- **Aufgeräumt: die Pipeline-Segmente entfallen ersatzlos (`static/css/style.css`).** Mit dem Umbau ist die `.pipe`-Markup-Familie in keinem Template mehr in Gebrauch - die zugehörigen 129 CSS-Zeilen sind entfernt, ebenso die dadurch doppelten Hero-Regeln. Der Test, der jedem Status eine Pipeline-Farbe abverlangte, prüft jetzt nur noch die weiterhin genutzten Chip-Farben; dafür prüft ein neuer Test, dass jede Aktionsfarbe der Startseite im CSS existiert.

## 2.54.0

Forecast-Einträge im Budget-Tracker zeigen jetzt Bank, Kontoart und Inhaber statt nur einer generischen Bezeichnung.

- **Bezeichnung um Bank/Kontoart/Inhaber ergänzt (`auszahlungs_sync.py`).** Bisher hieß ein Forecast-Eintrag ohne eigenen `zweck` schlicht "Prämienauszahlung" - bei mehreren gleichzeitig offenen Prämien im Budget-Tracker nicht auseinanderzuhalten. Heißt jetzt z.B. "Prämienauszahlung – Smartbroker · Depot · Max" (mit `zweck`: "für den Kontowechselservice – Smartbroker · Depot · Max").
- **Wirkt auch auf bereits bestehende Forecast-Einträge, sobald das Add-on neu startet.** `sende_alle_aktuellen()` meldet bei jedem Start den aktuellen Stand jeder Prämie erneut (siehe `main.py`) - der Budget-Tracker gleicht das über die `external_id` idempotent per "upsert" ab, ein bereits vorhandener Eintrag bekommt dabei die neue Bezeichnung. Ohne einen weiteren Neustart bleibt ein längst gemeldeter, seither unveränderter Eintrag bei der alten Bezeichnung - erst eine Änderung an der jeweiligen Prämie oder der nächste Start löst die Aktualisierung aus.
- **Nebenbei behoben: ein Absturz beim Anlegen/Ändern/Löschen einer Prämie, sobald `praemie.deal` in der Payload gebraucht wird (`auszahlungs_sync.py`).** Die Payload-Erstellung lief bisher in `after_commit` - zu spät für einen Lazy Load der neu gebrauchten `deal`-Beziehung, die Session ist zu dem Zeitpunkt bereits "committed" und lässt keine weiteren Abfragen mehr zu. Die Payload wird jetzt schon in `before_flush`/`after_flush` fertig gebaut, während die Session noch normal abfragbar ist. Zusätzlich ein Session.get()-Fallback für den Randfall, dass `deal`/`bank`/`inhaber` einer druckfrischen Zeile per rohem Fremdschlüssel statt per Objektzuweisung gesetzt wurden (SQLAlchemy löst das an einem frisch erzeugten Objekt sonst nicht zuverlässig lazy auf, derselbe Fall wie schon in `protokoll.py`).

## 2.53.2

Modaldialoge waren im dunklen Design hell geblieben, und ein Button-Text lief über den Rand hinaus.

- **Alle `<dialog>`-Elemente jetzt auch im dunklen Design dunkel (`static/css/style.css`).** `dialog.vk-dialog` und `dialog.todo-dialog` setzten nie `background`/`color` - `<dialog>` fällt ohne das auf den Browser-Standardhintergrund (`Canvas`/`CanvasText`) zurück, der die Theme-Variablen der Seite ignoriert. Betraf ausnahmslos jeden Dialog der App (Verwerfen, Übernehmen, Duplikat-Verwerfen, Bedingungen, Deal pflegen, Stornieren, Löschen, "Neu analysieren", "Zurücksetzen"), da sie sich alle nur diese zwei Klassen teilen.
- **"Trotzdem übernehmen" lief auf schmalen Handy-Breiten über den Button hinaus (`static/css/style.css`).** Drei gleich breite Buttons pro Vorschlagskarte mit `white-space: nowrap` - für das längste Label reichte der zugeteilte Platz nicht. Der Text bricht jetzt bei Bedarf in zwei Zeilen um, statt sichtbar über den Button hinauszulaufen.

## 2.53.1

Vorschlagskarten zeigen Hinweise jetzt direkt, und Duplikat-Gruppen zeigen Bedingungen je Quelle.

- **Hinweistext ("Bereits Kundin/Kunde bei...") schon auf der Kachel statt erst im Übernehmen-Dialog (`templates/vorschlaege.html`).** Der Sperrfrist-/Neukunden-Hinweis pro Person steckte bisher nur versteckt im "Für wen übernehmen?"-Dialog. Die bereits vorhandene, deduplizierte `g.ablehnungsgruende`-Liste wird jetzt unabhängig vom Status angezeigt (nicht mehr nur bei "automatisch_abgelehnt") - mit eigenem "Hinweis:"-Kasten (dezentes Orange) für alles außer echter automatischer Ablehnung (die bleibt rot wie bisher).
- **Bedingungen je Quelle in der Duplikat-Ansicht (`templates/vorschlaege.html`).** Wurde derselbe Deal aus mehreren Quellen gefunden (z.B. mydealz + Spartanien), zeigte jede Fundstelle bisher nur Betrag/Sperrfrist/Link - die Bedingungen gab es nur einmal für die ganze Gruppe. Jetzt zeigt jede Fundstelle ihre eigenen Bedingungen inkl. Kurz-Status ("alle erfüllbar"/"N zu prüfen"), damit sich vor der Auswahl vergleichen lässt, welche Quelle die einfacheren Bedingungen hat.

## 2.53.0

Listen im Tab „Zu erledigen" jetzt alphabetisch nach Bank sortiert, und das Protokoll archiviert die Dealseite als HTML statt nur zu verlinken.

- **Alle ToDo-Listen alphabetisch nach Bankname (`routers/todos.py`).** Bisher standen die Einträge in DB-Einfügereihenfolge (bzw. bei "Auf Prämie warten"/"Prämienauszahlung prüfen" nach Prüfdatum). Jetzt ist der Bankname der primäre Sortierschlüssel in jeder Kategorie sowie in "Erledigte Aufgaben" - bei gleicher Bank/gleichem Inhaber bleibt das bisherige Fälligkeitsdatum als Tiebreak wirksam, die Dringlichkeit bei mehreren offenen Prämien derselben Bank geht also nicht verloren. Manuelle Aufgaben ohne Deal landen mangels Bankname am Ende.
- **Protokoll-Einträge speichern jetzt eine gerenderte Momentaufnahme der Dealseite (`protokoll.py`, neue Spalte `protokoll.html_snapshot`, Migration 0020).** Der "Deal"-Link im Änderungsprotokoll zeigte bisher nur auf `deals/{id}` - die *aktuelle* Seite. Wird der Deal später gelöscht, läuft der Link ins Leere, obwohl der Protokoll-Eintrag selbst bewusst ohne Fremdschlüssel genau dafür bestehen bleibt (siehe models.ProtokollEintrag). Jeder Protokoll-Eintrag mit Deal-Bezug rendert jetzt zusätzlich `deal_snapshot.html` - eine eigenständige, von Login/Navigation unabhängige Archiv-Seite - und speichert sie mit ab. Ein neuer "Archiv"-Link neben der Deal-ID (`GET /protokoll/{id}/archiv`) bleibt dadurch auch nach dem Löschen des Deals abrufbar.
- **Nebenbei behoben: `bank_name`/`inhaber_name` im Protokoll konnten bei ganz frisch angelegten Deals leer bleiben (`protokoll.py`).** SQLAlchemy löst die `bank`/`inhaber`-Beziehung an einem soeben erst erstellten Objekt innerhalb von `after_flush` nicht zuverlässig lazy auf, wenn nur die rohe `bank_id`/`inhaber_id` gesetzt wurde (statt der Objektzuweisung `deal.bank = ...`, die die App selbst überall verwendet). Ein Fallback über `Session.get()` holt Bank/Inhaber in diesem Randfall jetzt zuverlässig nach - relevant für den neuen HTML-Snapshot, der sonst ohne Bank-/Inhaber-Namen dagestanden hätte.

## 2.52.3

Das Häkchen vor einer „Deal pflegen"-Zeile ist jetzt funktional: es markiert alle noch offenen Felder dieses Deals auf einen Schlag als „nicht nötig", statt nur dekorativ dazustehen.

- **Neuer Endpunkt `POST /deals/{id}/skip-alle-felder` (`routers/deals.py`).** Übernimmt alle laut `offene_felder()` aktuell offenen Felder in die Liste der übersprungenen Felder – dasselbe Ergebnis, als hätte man den Pflegen-Dialog geöffnet und bei jedem Feld einzeln auf × geklickt. Bewusst über `offene_felder()` statt einer vom Client mitgeschickten Feldliste ermittelt, damit nur tatsächlich offene Felder übersprungen werden können.
- **Echtes Häkchen statt dekorativer Fläche (`templates/todos.html`).** Die „Deal pflegen"-Zeile nutzte bisher wie alle anderen ToDo-Kategorien ein leeres `.check`-Kästchen ohne Funktion (anders als bei „Bedingungen" & Co. gab es dort ja keinen einzelnen Posten zum Abhaken). Jetzt sitzt dort dieselbe anklickbare Checkbox wie bei den anderen Kategorien, verknüpft mit dem neuen Endpunkt – ein Klick, und die ganze Zeile verschwindet aus der Liste.

## 2.52.2

„Nicht nötig" (×) zieht in den Pflegen-Dialog um, und ein Feld-Label wird konsistenter benannt.

- **× jetzt im Pflegen-Dialog statt als eigene Chips in der Übersicht (`templates/todos.html`).** Eingabe und „nicht nötig" gehören zusammen und lebten bisher an zwei Stellen: die Chips mit × in der Liste, die Eingabefelder erst im Dialog. Jetzt zeigt die Liste nur noch eine schlichte Vorschau der offenen Feldnamen, und der „Pflegen"-Dialog (vormals „Eingeben") bietet pro Feld die Eingabe und den ×-Button direkt nebeneinander. Der × sendet dabei über `formaction` denselben bestehenden `POST /deals/{id}/skip-field`-Endpunkt an, nur eben aus dem Dialog heraus statt aus einer eigenen Chip-Form.
- **× nochmal größer (`static/css/style.css`).** Das Tapziel ist jetzt 2,1×2,1rem statt 1,7×1,7rem groß.
- **„Zugangsdaten sichern" → „Zugangsdaten gesichert" (`derived.py`, `templates/todos.html`).** Einheitliche Benennung des Feld-Labels an allen Stellen, an denen es auftaucht (Pflegen-Dialog, Feld-Filter der ToDo-Liste).

## 2.52.1

„Deal pflegen" ohne Seitenwechsel: offene Felder werden jetzt direkt in einem Modaldialog eingegeben, und die Bedienelemente sind größer.

- **Neuer Pflegen-Dialog statt Sprung zur Bearbeiten-Seite (`templates/todos.html`, `routers/deals.py`).** Der „+"-Link neben jedem offenen Feld führte bisher auf `deals/{id}/edit#feld` – die komplette Bearbeiten-Seite, obwohl nur ein bis drei Felder fehlten. Ein neuer „Eingeben"-Button öffnet stattdessen einen Modaldialog mit ausschließlich den noch offenen Feldern dieses Deals (Kontonummer, Zugangsdaten gesichert, erwartete Auszahlung je Prämie). Der Dialog speichert über den neuen Endpunkt `POST /deals/{id}/felder`, der bewusst nicht die bestehende `deal_update()`-Route wiederverwendet: die liest die komplette Bearbeiten-Seite per `request.form()` und hätte bei den im schlanken Dialog fehlenden Feldern (Bank, Inhaber, Kontoart, ...) den restlichen Deal überschrieben. Der neue Endpunkt übernimmt nur Felder, die laut `offene_felder()` tatsächlich noch offen sind, und lässt ein leer gelassenes Feld unangetastet offen, statt einen vorhandenen Wert zu löschen.
- **Größere Buttons (`static/css/style.css`).** Der „×"-Button (Feld als „nicht nötig" abhaken) ist jetzt ein echtes, größeres Tapziel mit Rahmen statt eines kleinen Textzeichens, und der neue „Eingeben"-Button nutzt die normale, gut greifbare Button-Größe der App.

## 2.52.0

Morgendliche Benachrichtigung läuft jetzt über das zentrale HA-Skript `script.benachrichtigung_senden`.

- **`finder/notify.py` ruft `script.benachrichtigung_senden` statt einzelner `notify.*`-Dienste auf.** Der tägliche 06:00-Lauf sprach jedes konfigurierte Gerät bisher direkt per eigenem `notify.<dienst>`-Aufruf an. Jetzt geht genau ein Service-Call an das neu in Home Assistant angelegte Skript `script.benachrichtigung_senden` (Felder `geraete`, `titel`, `nachricht`, `quelle`), das zentral den gerätespezifischen Versand übernimmt (aktionsfähige Buttons bleiben so nutzbar) und den vollständigen Text fürs Benachrichtigungen-Dashboard protokolliert.
- **Option `benachrichtigungsgeraete` meint jetzt Geräte-Kennungen des Skripts, keine Notify-Dienstnamen mehr (`config.py`, `config.yaml`, Übersetzungen, `DOCS.md`).** Statt z. B. `mobile_app_pixel_8` trägt man jetzt die Kurz-Kennung aus dem Skript-Feld "Zielgeräte" ein, z. B. `sm_g990b`. Der neue Default `sm_g990b,sm_g990u,fp5` adressiert weiterhin alle drei bekannten Geräte (bisher deckte das der Platzhalter `notify` ab). Bestehende Installationen mit eigenem Wert in dieser Option müssen ihn einmalig auf die neuen Kennungen anpassen, sonst läuft der Skript-Aufruf ins Leere (wird geloggt, bricht den Lauf aber nicht ab).

## 2.51.2

Design-Umschalter jetzt optisch identisch mit dem Budget-Tracker.

- **Icon statt Textbeschriftung (`templates/base.html`, `static/css/style.css`).** Der Umschalter zeigte bisher „Auto"/„Hell"/„Dunkel" als Text. Er nutzt jetzt dieselben drei SVG-Icons (Kontrast-Kreis/Sonne/Mond) wie im Budget-Tracker, in einem gleich großen 36×36-Icon-Quadrat statt der Text-Pille – beide Apps sehen an dieser Stelle jetzt identisch aus. Funktion (Automatisch → Hell → Dunkel, `localStorage`, kein Aufblitzen) unverändert.

## 2.51.1

Robustere POST-Formulare – Ergebnis eines fachlichen Reviews der großen Module.

- **Verstümmelte Formulardaten lösten einen Serverfehler aus (`routers/vorschlaege.py`, `routers/todos.py`).** Die versteckten ID-Felder beim Übernehmen von Vorschlägen und das `deal_id`-Feld beim Anlegen einer Aufgabe wurden mit einem ungeprüften `int()` gelesen – ein nicht-numerischer Wert brach die Seite mit einem 500 ab, und eine unbekannte `deal_id` löste beim Speichern einen Fremdschlüssel-Fehler aus. Beide Wege übergehen ungültige Werte jetzt (bzw. hängen die Aufgabe ohne Deal an), dieselbe Robustheit, mit der die GET-Filter der Deals-Liste schon arbeiten.

Das Review der Fachlogik (Status-Pipeline und Kennzahlen in `derived.py`, Storno-Behandlung, Überfälligkeits- und Prüfdaten-Berechnung, das Finder-Matching mit Neukunden-/Sperrfrist-Prüfung und Dedup-Hash in `finder/matching.py`, der Deal-Import in `helpers.py`) ergab keine Korrektheitsfehler – die Logik ist in sich stimmig und durch die bestehende Testsuite abgedeckt. Die obige Härtung ist die einzige gefundene, umsetzungswürdige Inkonsistenz.

## 2.51.0

Design-Umschalter (Automatisch/Hell/Dunkel), Härtung der Weiterleitung und eine Schema-Untergrenze.

- **Design-Umschalter oben rechts (`base.html`, `static/css/style.css`).** Neben „Mehr" schaltet ein Knopf zwischen Automatisch → Hell → Dunkel um. „Automatisch" folgt weiter der Systemeinstellung; Hell/Dunkel setzen das Design fest und übersteuern das System in beide Richtungen. Die Wahl steckt in `localStorage` und überlebt einen Reload; ein kleines Kopf-Skript wendet sie so früh an, dass die Seite nicht kurz im falschen Design aufblitzt. Das CSS trägt den dunklen Tokensatz dafür zweimal (Systemeinstellung vs. ausdrückliche Wahl).
- **Weiterleitung gegen protokollrelative Ziele gehärtet (`ingress.py`).** `redirect()` stellt das Ingress-Präfix voran; ein Ziel wie `//host` wäre protokollrelativ aus der App herausgeführt. Alle heutigen Aufrufer übergeben feste interne Pfade – die Prüfung schließt die Tür trotzdem und leitet solche Ziele auf die Übersicht.
- **Mindestprämie im Schema auf `float(0,)` begrenzt (`config.yaml`).** Eine negative Mindestprämie ergäbe keinen Sinn und würde jeden Fund als „vorgeschlagen" durchlassen. Die kommagetrennten Freitext-Felder (`mydealz_gruppe`, `dealdoktor_feed_url`) bleiben bewusst `str` – ein `url`- oder `list()`-Typ bräche das Komma-Parsen.

## 2.50.1

Robustere Fehlerbehandlung und ein Seiteneffekt weniger – Angleichung an den Budget-Tracker.

- **Ungültige Adressen kamen als rohes JSON statt auf der Fehlerseite (`main.py`).** Eine nicht existierende Route (z. B. `/nichtda`) und ein nicht-ganzzahliger Pfadparameter (z. B. `/deals/abc`) lösten einen Starlette-404 bzw. einen Validierungsfehler (422) aus, die am bisherigen Fehler-Handler vorbeiliefen und als Pydantic-/Starlette-JSON auf dem Bildschirm landeten. Der Handler hängt jetzt an der Starlette-`HTTPException` (deckt Routing-404 mit ab), und ein zusätzlicher Handler fängt Validierungsfehler ab – beide zeigen die gewohnte Fehlerseite mit Navigation.
- **Backup-Download war ein Link, legte aber ein Backup an (`routers/backup.py`, `templates/backup.html`).** `GET /backup/herunterladen` erzeugt über `zip_erstellen()` eine frische Sicherung und rotiert ältere weg – ein Prefetch des Browsers oder ein Neuladen genügte, um die Rotation weiterzudrehen. Der Download läuft jetzt über ein POST-Formular (wie das Wiederherstellen darunter).

## 2.50.0

Dunkles Design und selbst ausgelieferte Schriften – GUI-Angleichung an den Budget-Tracker.

- **Dunkles Design nach Systemeinstellung (`static/css/style.css`).** Ein `@media (prefers-color-scheme: dark)`-Block belegt die Farb-Tokens neu; wer Home Assistant dunkel betreibt – die verbreitete Einstellung – bekommt beim Öffnen des Panels keine helle Fläche mehr. Nur die Variablen werden umgesetzt, alle Bausteine ziehen ihre Farben darüber; Status- und Akzentfarben sind für dunklen Grund aufgehellt. Die Hero-Kachel der Übersicht und der ausgewählte „Zu erledigen"-Reiter nutzen jetzt eigene `--hero-*`-Tokens, damit sie in beiden Designs tragen (vorher über `--ink` eingefärbt, was im Dunkeln helle Schrift auf hellem Grund ergeben hätte).
- **Schriften kommen vom Add-on statt von Google (`static/css/style.css`, `static/fonts/`).** Space Grotesk, Inter und IBM Plex Mono werden jetzt lokal ausgeliefert (WOFF2, Latin-Subset, ~150 KB) statt per `@import` von `fonts.googleapis.com`. Ohne Internet oder mit striktem Netzfilter fiel die Oberfläche vorher auf Systemschriften zurück (anderes Layout); außerdem sah Google die IP jedes Aufrufs aus dem Heimnetz. Dieselbe Umstellung wie im Budget-Tracker.

## 2.49.10

Übersicht: Segmente mit Zähler 0 werden ausgegraut, damit auf einen Blick klar ist, wo etwas ansteht.

- **Leere Segmente gedimmt:** In den drei Kacheln "Pipeline", "Aufgaben & Pflege" und "Vorschläge" werden Segmente mit Zähler 0 nun mit reduzierter Deckkraft und grauem Balken angezeigt (analog zu den bereits ausgegrauten leeren Kategorien auf der "Zu erledigen"-Seite). Segmente mit Inhalt bleiben normal farbig hervorgehoben.
- Weiterhin normal anklickbar, nur optisch zurückgenommen.

## 2.49.9

Übersicht auf dem Handy ohne Scrollen sichtbar: kompaktere Kacheln und kürzere Beschriftungen.

- **Kompaktere Abstände auf dem Handy:** Innenabstände der Kacheln, Zwischenräume und die Prämien-Zahl in der Hero-Kachel sind auf schmalen Bildschirmen (< 600px) kleiner, ohne dass Inhalte wegfallen.
- **Pipeline-Kachel in 4 statt 3 Spalten:** Die sieben Status passen dadurch in zwei statt drei Zeilen. Die Beschriftungen sind dafür in dieser Kachel gekürzt (z. B. "Auf Prämie warten" → "Prämie warten", "Prämienauszahlung prüfen" → "Auszahlung prüfen") - Status-Chips und der Deals-Filter zeigen weiterhin die vollen Bezeichnungen.
- **"Aufgaben & Pflege" kompakter:** "Manuelle Aufgaben" heißt in dieser Kachel nun kurz "Aufgaben", passt dadurch einzeilig statt zweizeilig.
- **Reihenfolge getauscht:** "Pipeline" steht jetzt vor "Aufgaben & Pflege".
- Damit passen auf gängigen Handygrößen (z. B. iPhone 12-16) alle vier Kacheln der Übersicht inklusive Tableiste ohne Scrollen auf den Bildschirm.

## 2.49.8

Benennung und ausführliche Beschreibungen für alle Add-on Konfigurationsparameter in Deutsch und Englisch hinzugefügt.

- Alle 11 Konfigurations-Optionen der App (darunter `demo_modus`, `anthropic_api_key`, `anthropic_model`, `mindestpraemie`, `mydealz_gruppe`, `spartanien_url` und `dealdoktor_feed_url`) haben nun übersetzte, benutzerfreundliche Namen und ausführliche Hilfetexte erhalten, die direkt im Home Assistant Konfigurations-Interface angezeigt werden.
- Anpassung und Erweiterung des Unit-Tests `test_translations_are_valid`, um die Vollständigkeit aller konfigurierten Übersetzungsschlüssel dauerhaft sicherzustellen.

## 2.49.7

Die Seite „Deals" wurde in die Haupt-Navigationsleiste verschoben.

- **Leichtere Erreichbarkeit:** Die Deals-Übersichtsseite befindet sich nun direkt als vierter Menüpunkt in der Desktop-Navigation sowie in der mobilen Tab-Leiste unten (links von „Vorschläge"), statt wie bisher versteckt im „Mehr"-Menü.

## 2.49.6

Neuer Feld-Filter für die ToDo-Kategorie "Deal pflegen".

- **Filterung nach zu pflegendem Feld:** Die ToDo-Liste im Bereich "Deal pflegen" kann nun gezielt nach den drei pflegbaren Angaben gefiltert werden: **Kontonummer**, **Zugangsdaten sichern** und **Erwartete Auszahlung** (analog zum Quelle-Filter bei den Prämien-ToDo-Kategorien).
- **Kontext-Anzeige:** Der neue Feld-Filter wird ausschließlich im Tab "Deal pflegen" angezeigt und ist bei den anderen Tabs per CSS ausgeblendet, um die Benutzeroberfläche übersichtlich zu halten.

## 2.49.5

Darstellung der nicht-linearen Aufgaben (Manuelle Aufgaben, Deals pflegen, Zu prüfen) auf der Startseite in einer gemeinsamen Zeile.

- **Kachel „Aufgaben & Pflege" auf der Übersicht:** Die bisherige einzelne Kachel „Deal pflegen" wurde durch eine neue Kachel „Aufgaben & Pflege" ersetzt, die nun „Manuelle Aufgaben" (Verlinkung auf `todos?tab=manuell`), „Deals pflegen" (Verlinkung auf `todos?tab=pflegen`) und „Zu prüfen" (Verlinkung auf `todos?tab=pruefen`) in einer Zeile mit der jeweiligen Anzahl darstellt.
- Damit sind alle offenen Aufgaben, unvollständigen Deals und auffälligen Fäden direkt von der Startseite aus aufrufbar und auf einen Blick quantifizierbar.

## 2.49.4

Asynchrones Anlegen von Prämien, Bedingungen, Aufgaben und Links auf der Bearbeitungsseite eines Deals ohne Neuladen der Seite.

- **Kein Neuladen beim Hinzufügen von Elementen:** Das Hinzufügen von Prämien, Bedingungen, Aufgaben und Links auf der Bearbeitungsseite eines Deals erfolgt nun asynchron über die Fetch-API.
- **Erhalten der ungespeicherten Eingaben:** Andere bereits vorgenommene Änderungen an Textfeldern (wie Kommentar, Kündigungshinweise, etc.) werden durch das Anlegen von neuen Unterelementen nicht mehr gelöscht oder zurückgesetzt.

## 2.49.3

Zusätzlicher Speichern-Button auf der Deal-Detailseite im Bearbeitungsmodus.

- **Speichern-Button auch in der oberen Appbar:** Im Bearbeitungsmodus wird der Speichern-Button nun auch in der oberen Appbar an der Stelle angezeigt, an der sich im Nur-Lese-Modus der Bearbeiten-Button befindet. Dies erleichtert das Speichern von Änderungen, ohne ans Ende der Seite scrollen zu müssen.

## 2.49.2

Klick auf “Auf Kündigung warten” auf der Startseite leitet nun direkt auf die Deals-Liste mit entsprechendem Filter weiter.

- **Verlinkung von der Übersicht angepasst:** Wenn ein Nutzer auf die Kachel „Auf Kündigung warten” in der Pipeline der Übersichtskarte klickt, wird er nun direkt auf `/deals?status=wartet_auf_kuendigung` weitergeleitet.
- **Konsistenz mit abgeschlossenen Deals:** Dies entspricht dem Verhalten der Kachel „Abgeschlossen” und stellt sicher, dass die betroffenen Deals mit allen ihren Details direkt gefiltert betrachtet werden können.

## 2.49.1

Eigenes App-Icon statt Browser-Standard-Favicon.

- Neues Icon-Motiv (Medaillon mit Stern und Bändern), passend zum
  Budget-Tracker als Schwester-Add-on gestaltet: gleiche Kachel-Grundfarbe
  (Ink-Navy zu Accent-Grün) und gleiche Linienstärke, nur das Motiv
  unterscheidet die beiden.
- `icon.png`/`logo.png` im Add-on-Wurzelverzeichnis: das liest der
  Supervisor direkt aus dem Repository, unabhängig vom Docker-Image, und
  zeigt es im Store sowie in der Add-on-Übersicht.
- `favicon.png`/`apple-touch-icon.png` unter `static/img/` verlinkt im
  `<head>` - bislang fehlte `<link rel=”icon”>` komplett, der Tab zeigte nur
  das generische Browser-Symbol.

## 2.49.0

**Die beim Wiederherstellen eines Backups übernommene Add-on-Konfiguration überstand bisher keinen Neustart.** `wiederherstellen()` (seit 2.48.0) schrieb die im Backup enthaltene `options.json` nur lokal in `/data` - Supervisor überschreibt diese Datei aber bei jedem Add-on-Start unbesehen mit dem Stand aus seinem eigenen Konfigurationsspeicher. Die Bestätigungsseite wies zwar darauf hin, dass man die Werte zusätzlich von Hand in der Add-on-Konfiguration nachtragen müsse - genau das war der eigentliche Mangel.

- `wiederherstellen()` schreibt die wiederhergestellte Konfiguration jetzt zusätzlich über die Supervisor-API (`POST /addons/self/options`, siehe `_supervisor_optionen_setzen()`) in den dauerhaften Konfigurationsspeicher - über dieselbe `SUPERVISOR_TOKEN`-Umgebungsvariable, die `finder/notify.py` bereits für Push-Benachrichtigungen nutzt.
- Dafür neu im Manifest: `hassio_api: true` (bisher fehlte es hier; der Budget-Tracker hat es bereits für seine eigene Supervisor-Anbindung).
- Gelingt der API-Aufruf, übersteht die Konfiguration jeden folgenden Neustart, ohne dass noch etwas von Hand nachgetragen werden muss. Die Bestätigungsseite unterscheidet jetzt zwischen “dauerhaft übernommen” und dem bisherigen Fallback-Hinweis (z.B. bei einem Backup mit inzwischen entfernten Optionen, das der Supervisor ablehnt, oder außerhalb des Add-on-Containers ganz ohne Token).

## 2.48.1

Übernommene Vorschläge bleiben jetzt nachvollziehbar sichtbar, mit
gegenseitiger Verlinkung zum daraus entstandenen Deal.

- Bisher verschwand ein Vorschlag beim Übernehmen spurlos - die Zeile blieb
  zwar (wegen der Duplikat-Erkennung) in der Datenbank erhalten, wurde aber
  nirgends mehr angezeigt. Jetzt gibt es auf der Vorschläge-Seite eine eigene,
  eingeklappte Sektion “Übernommen” (analog zu “verworfen”), mit einem
  eigenen Status-Filter und Zähler-Chip.
- Neue Spalte `deal_id` auf den Vorschlägen verknüpft eine übernommene Zeile
  mit dem daraus entstandenen Deal - die Karte zeigt dafür einen “Deal
  ansehen →”-Link. Umgekehrt zeigt die Deal-Detailseite jetzt einen Hinweis
  “Entstanden aus einem übernommenen Vorschlag vom ...” mit Link zurück, falls
  zutreffend. Wird der Deal später gelöscht, bleibt die Vorschlags-Zeile
  erhalten, nur die Verknüpfung wird geleert.
- Migration 0019 verknüpft rückwirkend auch bereits übernommene Alt-Vorschläge
  mit ihrem Deal, per Best-Effort-Abgleich über Inhaber, Bank und Kontoart
  (bei Mehrdeutigkeit zusätzlich über den zeitlich nächstgelegenen Deal).
  Nicht eindeutig zuordenbare Altzeilen bleiben bewusst unverknüpft statt
  falsch zu verlinken, und werden beim Update im Log aufgeführt.

## 2.48.0

Datenbank-Backup direkt aus der App: neue Seite „Backup” (im „Mehr”-Menü) zum Herunterladen und Wiederherstellen.

- **Backup herunterladen:** legt eine frische, konsistente Kopie der Datenbank an (über die SQLite-Backup-API, damit ein laufender Schreibvorgang von Scheduler/Web-Anfragen nicht mitten im Kopieren erwischt wird), bündelt sie mit der aktuellen Add-on-Konfiguration (`options.json`) in einem ZIP und liefert es direkt zum Download - vorher ließ sich an die Datenbankdatei nur über Datei-Zugriff auf den Host herankommen.
- **Backup wiederherstellen:** nimmt ein ZIP oder eine rohe `.db`-Datei entgegen und ersetzt damit die laufende Datenbank sowie, falls im ZIP enthalten, auch `options.json`. Die hochgeladene Datei wird vorher geprüft (gültiges SQLite, `PRAGMA integrity_check`, erwartete Tabellen vorhanden) und in einer Kopie per Alembic auf den aktuellen Schema-Stand migriert, damit auch ältere Backups funktionieren; erst wenn das gelingt, entsteht automatisch ein Sicherheits-Backup des bisherigen Stands und die Datei wird ausgetauscht. Schlägt ein Schritt fehl, bleibt die laufende Datenbank unangetastet. Die Bestätigungsseite weist darauf hin, dass ein anschließender Add-on-Neustart eine wiederhergestellte `options.json` wieder verwirft (Supervisor schreibt sie bei jedem Start aus dem eigenen Konfigurationsstand neu) und empfiehlt trotzdem einen Neustart, damit Scheduler und Budget-Tracker-Sync den neuen Datenbank-Stand übernehmen.
- Die letzten 10 manuellen Backups bleiben in `/data/backups` erhalten, ältere werden automatisch entfernt - unabhängig von der bestehenden, unrotierten Sicherheitskopie unmittelbar vor einer Migration (`praemien.db.bak`).

## 2.47.1

Nachtrag bestehender Prämien für den Budget-Tracker-Sync (2.47.0).

- **Bestehende Prämien mit erwarteter Auszahlung wurden nach dem Update auf 2.47.0 nicht sichtbar, solange niemand sie bearbeitet hat:** Der Sync meldete bisher nur *künftige* Änderungen - eine Prämie, die schon vorher einen erwarteten Monat hatte, löste nie ein Ereignis aus. Bei jedem Start wird jetzt einmal der aktuelle Stand aller Prämien an den Budget-Tracker gemeldet (`auszahlungs_sync.sende_alle_aktuellen()`), unabhängig davon, ob sich etwas geändert hat - über die external_id im Budget-Tracker ohnehin idempotent.
- **Erfolgreich gesendete Sync-Events werden jetzt geloggt** (vorher nur bei Fehlern oder fehlendem SUPERVISOR_TOKEN) - macht im Log sichtbar, ob ein Ereignis überhaupt abgeschickt wurde.

## 2.47.0

Automatischer Sync von Prämien-Auszahlungen in den Budget-Tracker.

- **Jede Auszahlung wird jetzt als Forecast im Budget-Tracker nachgeführt:** Wird eine Prämie angelegt, im Betrag oder im erwarteten Auszahlungsmonat geändert oder gelöscht, meldet der Prämien-Tracker das automatisch per Home-Assistant-Event an das Budget-Tracker-Add-on, das daraus einen Forecast-Eintrag im Topf "Sonderausgaben" anlegt, aktualisiert oder wieder entfernt (siehe `app/praemien_tracker/auszahlungs_sync.py`). Wird eine Prämie als "erhalten" markiert oder ist kein erwarteter Monat gepflegt, entfernt der Budget-Tracker einen zuvor angelegten Forecast-Eintrag wieder - eine bereits erhaltene Auszahlung soll die Prognose nicht länger belasten.
- Da `auszahlung_erwartet` nur einen Monat kennt, wird für den Forecast-Termin der 15. dieses Monats als Näherung verwendet.
- Setzt voraus, dass das Budget-Tracker-Add-on ab Version 1.34.0 läuft (dort neu: der Empfang dieser Events).

## 2.46.1

Neue ToDo-Kategorie "Deal pflegen": führt die bisherige eigene
"Vollständigkeit"-Seite und die alte "Zugangsdaten"-Kategorie in "Zu
erledigen" zusammen.

- Die Seite "Vollständigkeit" (Menüpunkt unter "Mehr") entfällt komplett -
  ihr Inhalt steckt jetzt als eigene Kategorie "Deal pflegen" direkt hinter
  "Manuelle Aufgaben" in "Zu erledigen", noch vor "Bedingungen". Jeder Deal
  mit einer fehlenden Kontonummer, ungesicherten Zugangsdaten oder einer
  offenen Prämie ohne erwartetes Auszahlungsdatum landet dort als eigener
  Eintrag mit einem Feld-Chip je offener Angabe - "+" springt zum jeweiligen
  Feld im Bearbeiten-Formular, "×" markiert es als "nicht nötig" (wie bisher
  auf der Vollständigkeits-Seite). Freibetrag ist bewusst nicht mehr Teil
  davon.
- Die alte "Zugangsdaten"-Kategorie mit ihrer Einzel-Checkbox entfällt - das
  Feld wird jetzt genauso wie Kontonummer/Auszahlung über "Deal pflegen"
  gepflegt.
- "Deal pflegen" ist bewusst kein siebter Pipeline-Status: ein Deal kann
  gleichzeitig einen der sechs echten Status UND offene Angaben haben. Auf
  der Übersicht bekommt es deshalb eine eigene Kachel neben der
  Pipeline-Kachel, nicht ein zusätzliches Pipeline-Segment.
- Migrations-Hinweis für bestehende Add-on-Installationen: keine, die
  zugrunde liegenden Datenbank-Felder (kontonummer, zugangsdaten_gespeichert,
  auszahlung_erwartet, uebersprungene_felder) bleiben unverändert.

## 2.46.0

Deal-Detailseite wird standardmäßig im Read-only Modus geöffnet.

- **Detailseite statt Bearbeiten-Formular beim Navigieren:** Jeder Navigationslink, der bisher direkt zur Bearbeitungsseite (`/deals/{id}/edit`) geführt hat (unter anderem aus der ToDo-Liste, der Vollständigkeit, den Sperrfristen und dem Änderungsprotokoll), öffnet nun standardmäßig die schreibgeschützte Detailseite (`/deals/{id}`).
- **Sicherheit vor versehentlichen Änderungen:** Damit wird ein versehentliches Ändern oder Löschen von Daten beim bloßen Anschauen von Deals zuverlässig verhindert. Über den dortigen “Bearbeiten”-Button kann die Bearbeitungsseite weiterhin gezielt aufgerufen werden.

## 2.45.2

Beim Löschen eines Elements auf der Deal Detailseite wird die Seite nicht mehr neu geladen und andere gemachte Änderungen an Texten gehen nicht mehr verloren.

- Das Löschen von Prämien, Bedingungen, Aufgaben und Links auf der Bearbeitungsseite eines Deals erfolgt nun asynchron im Hintergrund über die Fetch-API.
- Die gelöschte Zeile wird direkt aus der Ansicht entfernt, ohne die Seite neu zu laden. Dadurch bleiben alle noch nicht gespeicherten Eingaben in anderen Textfeldern erhalten.

## 2.45.1

Nach dem Speichern der Deal-Detailseite wechselt die Ansicht wieder automatisch in den Nur-Lese-Modus (Read-Only-Modus).

- Bisher verblieb die App nach dem Klicken auf „Speichern” auf der Bearbeitungs-Seite im Editier-Modus.
- Nun wird der Nutzer direkt auf die Nur-Lese-Detailansicht des Deals weitergeleitet, um versehentliche Änderungen zu vermeiden.

## 2.45.0

Layout der Deal-Bearbeitungsseite optimiert und Sicherheitsabfragen über Modal-Dialoge eingeführt.

- **Speichern-Button ganz nach unten verschoben:** Auf der Bearbeitungsseite eines Deals wurde der “Speichern”-Button ganz an das Ende der Seite verschoben.
- **Buttons für Löschen und Abbrechen/Stornieren platziert:** Direkt über dem Speichern-Button befinden sich nun die Buttons “Deal abbrechen (stornieren)” und “Deal löschen”.
- **Einführung von Modal-Dialogen zur Bestätigung:** Statt der bisherigen einfachen Browser-Bestätigung öffnen diese Buttons nun moderne, benutzerfreundliche Modal-Dialoge zur Bestätigung der Aktionen.

## 2.44.4

Übersicht: Kachel „Abgeschlossen" in der Pipeline-Karte verlinkt nun auf die Deals-Liste und zeigt dort alle abgeschlossenen Deals an.

- Wenn ein Nutzer auf die Kachel „Abgeschlossen" in der Pipeline der Übersichtskarte klickt, wird er nun auf `/deals?status=abgeschlossen` weitergeleitet.
- Dadurch lassen sich die bereits erfolgreich beendeten Deals direkt und gefiltert betrachten, anstatt auf die leere ToDo-Seite geführt zu werden.

## 2.44.3

Übersicht: Pipeline-Kacheln verlinken nun auf den zugehörigen Bereich in „Zu erledigen" (ToDos) statt auf die Deals-Liste.

- Wenn ein Nutzer auf eine Pipeline-Kachel der Übersicht klickt, gelangt er nun direkt zu der entsprechenden ToDo-Kategorie im Tab-System der „Zu erledigen"-Seite.
- Bisher führten diese Kacheln fälschlicherweise auf die gefilterte Deals-Liste.

## 2.44.2

Beim Abbrechen/Stornieren eines Deals werden nun auch alle zugehörigen
Aufgaben automatisch geschlossen (erledigt) und nicht nur die Bedingungen.

## 2.44.1

Schönere Benennung und Beschreibung der Option für den nächtlichen Kündigungshinweis-Batch in den Übersetzungstabellen.

- Die Option `kuendigung_hinweise_batch_aktiv` wird nun im Home Assistant Konfigurations-Interface unter dem Namen "Kündigungshinweis-Batch aktiv" mitsamt einer verständlichen Beschreibung angezeigt.

## 2.44.0

„Zu erledigen": das Ausgrauen-statt-Verstecken aus 2.43.0 gilt jetzt für
alle Kacheln, nicht nur für die beiden Prämien-Bereiche.

- Bisher blieben nur "Auf Prämie warten" und "Prämienauszahlung prüfen"
  immer sichtbar. Alle anderen Kategorien - auch "Manuelle Aufgaben" -
  verschwanden weiterhin komplett aus der Navigation, sobald es dort gerade
  nichts gab. Jetzt sind alle acht Kacheln immer da: mit Inhalt normal, ganz
  ohne Inhalt sichtbar ausgegraut statt versteckt - inklusive "Manuelle
  Aufgaben", die weiterhin normal anklickbar bleibt und dahinter unverändert
  den "+ Neue Aufgabe"-Button zeigt.

## 2.43.0

„Zu erledigen": die beiden Prämien-Kacheln verschwinden nie mehr, sondern
werden ausgegraut, wenn es dort wirklich nichts gibt.

- Bislang blieben "Auf Prämie warten" und "Prämienauszahlung prüfen" nur
  sichtbar, solange sie ohne Quelle-Filter Inhalt hätten (2.42.0) - gab es die
  Kategorie auch ungefiltert gar nicht, verschwand die Kachel weiterhin
  komplett. Jetzt sind beide Kacheln immer da: mit Inhalt normal, ohne
  jeglichen Inhalt (auch ungefiltert) sichtbar ausgegraut (gestrichelter
  Rand, gedimmt) statt versteckt. Bleibt weiterhin anklickbar und zeigt dann
  "Aktuell nichts offen."
- Der Hinweistext im Panel unterscheidet jetzt zwei Fälle: "Aktuell nichts
  offen." bei wirklich leerer Kategorie, "Nichts für diese Quelle." wenn nur
  der Filter gerade alles ausblendet.

## 2.42.0

„Zu erledigen": zwei Bugs beim Filtern nach Quelle behoben.

- **Verschwindende Kachel:** Blendete der Quelle-Filter alle Einträge einer
  der beiden Prämien-Kategorien aus, verschwand die zugehörige Kachel
  komplett - von dort aus ließ sich der Filter then nicht mehr zurücksetzen.
  Die Kachel bleibt jetzt (mit Zähler 0 und dem Hinweis "Nichts für diese
  Quelle.") sichtbar, solange es für sie ohne den Filter Einträge gäbe; nur
  wenn eine Kategorie wirklich komplett leer ist, bleibt sie weiterhin weg.
- **"Filtern" sprang auf "Manuelle Aufgaben":** Ein Tab-Wechsel läuft rein
  clientseitig über CSS (kein Seitenaufruf), das versteckte tab-Feld im
  Filterformular enthielt deshalb weiterhin den beim letzten Laden aktiven
  Tab, nicht den gerade sichtbaren. Der Quelle-Filter besteht jetzt aus zwei
  eigenen Formularen - je eines pro Prämien-Tab mit fest eingetragenem
  Tab-Wert - sodass "Filtern" immer auf dem sichtbaren Tab bleibt.
- Neue Tests für beide Fehlerbilder.

## 2.41.1

**Kontoart** in der ToDo-Liste und bei manuellen Aufgaben: Die Kontoart
(z. B. Giro, Depot) wird nun sichtbar zwischen Banknamen und Inhabernamen
angezeigt – auch im Auswahl-Dropdown „Deal" beim Anlegen einer neuen manuellen
Aufgabe (z. B. `Testbank · Depot · Max`).

## 2.41.0

„Zu erledigen": Der „+ Neue Aufgabe"-Button steht jetzt an derselben Stelle
wie der Quelle-Filter.

- Analog zum Quelle-Filter (2.40.0) steht auch „+ Neue Aufgabe" jetzt unter
  der Status-Kachel-Navigation und über dem eigentlichen ToDo-Inhalt, statt
  wie bisher ganz oben vor den Kacheln. Sichtbar bleibt er weiterhin nur auf
  dem Tab „Manuelle Aufgaben".

## 2.40.0

„Zu erledigen": „Neue Aufgabe" hinter einem Button verborgen, Quelle-Filter
unter die Status-Kacheln verschoben.

- „Neue Aufgabe" stand bisher als dauerhaft offenes Formular über den
  Status-Kacheln. Es ist jetzt ein `<details>`-Umschalter ("+ Neue Aufgabe"),
  standardmäßig eingeklappt - reines HTML/CSS wie die übrigen
  Aufklapp-Elemente im Projekt, kein JavaScript.
- Der Quelle-Filter stand bisher ganz oben, unabhängig vom gewählten Tab.
  Er steht jetzt unterhalb der Status-Kacheln und oberhalb des eigentlichen
  ToDo-Inhalts - weiterhin nur sichtbar auf „Auf Prämie warten" und
  „Prämienauszahlung prüfen" (siehe 2.39.0).

## 2.39.0

„Zu erledigen": „Neue Aufgabe"/„Erledigte Aufgaben" und der Quelle-Filter
erscheinen jetzt nur noch dort, wo sie inhaltlich hingehören.

- „Neue Aufgabe" und „Erledigte Aufgaben" waren bisher immer sichtbar,
  unabhängig vom gewählten Tab - dabei gehören beide fachlich zu „Manuelle
  Aufgaben". Sie erscheinen jetzt ausschließlich, wenn dieser Tab aktiv ist.
- Der Quelle-Filter (Spartanien/Bank) ergibt nur auf den beiden Prämien-Tabs
  „Auf Prämie warten" und „Prämienauszahlung prüfen" einen Sinn und wird
  jetzt auch nur dort angezeigt.
- Umgesetzt über CSS (`body:has(#todotab-<slug>:checked) ...`), dieselbe
  Technik wie die bestehende Tab-Umschaltung - kein JavaScript nötig.
- „Manuelle Aufgaben" bleibt jetzt immer als Tab wählbar, auch ganz ohne
  offene Aufgabe - sonst gäbe es keine Möglichkeit mehr, die erste Aufgabe
  anzulegen. Der Tab, der beim Öffnen der Seite automatisch aktiv ist, bleibt
  aber weiterhin die erste Kategorie mit tatsächlichem Inhalt.
- **Kontoart** in der ToDo-Liste („Zu erledigen") und bei manuellen Aufgaben:
  Bei allen abgeleiteten Aufgaben sowie bei manuellen Aufgaben wird die Kontoart
  (z. B. Giro, Depot) gut sichtbar zwischen dem Banknamen und dem Inhabernamen
  angezeigt (z. B. `Testbank · Depot · Max`). Auch im Auswahl-Dropdown „Deal"
  beim Anlegen einer neuen manuellen Aufgabe wird die Kontoart nun konsequent
  zwischen Bank und Inhaber aufgeführt.

## 2.38.1

Test-Benachrichtigung entfernt: Button und Endpoint gelöscht.

## 2.38.0

„Zu erledigen": Status-Navigation von einer scrollenden Pillen-Reihe auf ein
Kachel-Grid umgestellt.

- Bei 6-8 Kategorien mit teils langen Labels (z. B. "Prämienauszahlung
  prüfen") lief die bisherige Pillen-Reihe seitlich aus dem Bildschirm und
  musste horizontal gescrollt werden; die unterschiedlich breiten Pillen
  wirkten zudem unruhig aneinandergereiht.
- Jetzt ein zweispaltiges Kachel-Grid: gleich breite, ausgerichtete Kacheln,
  kein Scrollen mehr nötig (wächst nach unten statt zur Seite). Jede Kachel
  zeigt einen farbigen Punkt in derselben Kategoriefarbe wie der Tag in der
  Gruppen-Überschrift darunter - eine durchgängige Farbsprache zwischen
  Navigation und Inhalt. Ab 560px Breite wächst das Grid automatisch auf mehr
  Spalten.

## 2.37.1

Keine Verhaltensänderung.

## 2.37.0

Neuer Status **"Prämienauszahlung prüfen"**: der bisherige Status "Auf Prämie
warten" trennt jetzt danach, ob das nächste Prüfdatum schon erreicht ist.

- Der bisherige Status `"Auf Prämie warten"` deckte zwei fachlich
  unterschiedliche Situationen ab: "wartet noch" und "sollte jetzt geprüft
  werden". Ein Deal ist jetzt in `"Prämienauszahlung prüfen"`, sobald das
  Prüfdatum einer offenen Prämie erreicht oder überschritten ist - solange
  alle offenen Prämien noch in der Zukunft liegen, bleibt er in
  `"Auf Prämie warten"`.
- Der neue Status erscheint in der Pipeline-Karte der Übersicht und ist auf
  der "Zu erledigen"-Seite voll integriert (eigener Tab, Sortierung nach
  Prüfdatum, Filterung nach der Quelle der Prämie).
- Die Zuordnung der ToDo-Zeilen erfolgt je Einzelprämie nach ihrem eigenen
  Prüfdatum, nicht pauschal nach dem Deal-Status - ein Deal mit mehreren
  offenen Prämien kann dadurch gleichzeitig in beiden Kategorien auftauchen,
  jede Prämie an der fachlich richtigen Stelle. Der Deal-Status selbst bleibt
  eindeutig: er zeigt "Prämienauszahlung prüfen", sobald irgendeine offene
  Prämie fällig ist.

## 2.36.0

„Alle neu analysieren" frischt jetzt gezielt nur die handlungsrelevanten Karten
auf, entfernt veraltete Dubletten und erklärt sich im Bestätigungsdialog.

- **Nur vorgeschlagen/zu prüfen wird neu analysiert.** Funde, die aktuell keine
  vorgeschlagene oder zu prüfende Karte haben, werden übersprungen -
  automatisch abgelehnte Karten bleiben unangetastet (keine ungewollte
  Wiederbelebung), übernommene und verworfene ohnehin. Nebeneffekt: deutlich
  weniger API-Aufrufe, weil nur die wirklich gemeinten Karten erneut extrahiert
  werden. Neue, noch nicht vorgeschlagene Angebote sucht weiterhin „Jetzt
  suchen".
- **Keine Dubletten mehr.** Findet die Neuanalyse mehr oder andere Bedingungen
  (dadurch anderer Inhalts-Hash), ersetzt die aufgefrischte Karte die alte
  automatisch - die veraltete, noch offene Zeile derselben URL/Person wird
  entfernt statt daneben stehen zu bleiben. Damit lassen sich bestehende
  Vorschläge auf die neue Struktur (Bedingungs-Kennzahlen, Teilprämien-
  Zuordnung, Prämienzweck) heben, ohne vorher „Zurücksetzen" zu brauchen.
- **Erklärender Bestätigungsdialog.** Der Dialog hinter „Alle neu analysieren"
  benennt jetzt ausdrücklich, was aufgefrischt wird, was unangetastet bleibt
  und dass neue Angebote über „Jetzt suchen" kommen.

## 2.35.2

- **Optimierung der ToDo-Liste ("Zu erledigen"):**
  - Sortierung der Kategorie "Auf Prämie warten" nach dem Datum der nächsten Prüfung aufsteigend (frühestes Datum ganz oben).
  - Neuer Filter oben in der ToDo-Liste für die Quelle der Prämie (Spartanien oder Bank). Der Filter bleibt bei allen Aktionen (Abhaken, Verschieben, Löschen) erhalten.

## 2.35.1

- **Fehlerbehebung bei "Auf Prämie warten":**
  - Das erwartete Auszahlungsdatum korrigiert nun automatisch das nächste Prüfdatum, falls dieses in der Vergangenheit oder vor dem erwarteten Monat liegt.
  - Beim Ändern des erwarteten Auszahlungsdatums wird das manuelle Prüfdatum zurückgesetzt.
  - Mehrere offene Prämien desselben Deals werden nun als separate Zeilen angezeigt statt in einem modalen Dialog gruppiert zu werden.

## 2.35.0

Teilprämien und ihre Bedingungen beim Anlegen sichtbar - und der Prämienzweck
bleibt am Deal erhalten.

**A) Zuordnung in der Anlegen-Vorschau sichtbar.** Der „Übernehmen bestätigen"-
Dialog zeigt jetzt zu jeder Teilprämie ihren Zweck („für den
Kontowechselservice") und zu jeder Bedingung, falls zutreffend, die
Teilbetrags-Zuordnung („nur für 250 € von Santander"). So ist schon beim
Anlegen erkennbar, welche Auflage zu welchem Teilbetrag gehört und welche
Zeilen sich weglassen lassen, wenn ein Teilbetrag nicht mitgenommen wird
(bisher lief das nur verdeckt mit).

**B) Prämienzweck wird am Deal gespeichert.** Die reale Prämie kannte bisher nur
Quelle und Betrag; der Zweck-Text aus dem Angebot ging beim Übernehmen
verloren. Jede Prämie trägt jetzt ein optionales Feld `zweck` - die Extraktion
füllt es aus der Prämien-Aufteilung, es wandert über die Vorschau bis zum Deal
und erscheint auf der Deal-Detailseite hinter dem Betrag. Neue Migration `0018`
ergänzt die Spalte `zweck` auf `praemien`.

## 2.34.0

Bedingungen werden auf der Vorschlagskarte jetzt nach Teilprämie gruppiert
dargestellt.

- Sind einer oder mehreren Bedingungen Teilbeträge zugeordnet (`gilt_fuer`,
  siehe 2.33.0), zeigt die Karte je Teilbetrag eine eigene Gruppe mit
  Überschrift: zuerst **„Für alle Teilbeträge"** (Grundvoraussetzungen ohne
  Zuordnung), darunter je eine Gruppe **„Nur für &lt;Teilprämie&gt;"** mit den
  Auflagen, die genau diesen Teilbetrag freischalten. So ist auf einen Blick
  erkennbar, welche Bedingungen sich erübrigen, wenn ein Teilbetrag bewusst
  nicht mitgenommen wird.
- Gibt es keine Teilbetrags-Zuordnung, bleibt die Bedingungsliste wie bisher
  schlicht (flach, ohne Überschriften). Der Inline-Hinweis „nur für …" bleibt
  auf der Deal-Detailseite erhalten; keine Datenbank- oder Schemaänderung
  nötig, reine Anzeige.

## 2.33.0

Bedingungen lassen sich jetzt einzelnen Teilprämien zuordnen - sichtbar, welche
Auflage zu welchem Teilbetrag gehört.

**Warum:** Angebote teilen die Prämie oft in Teilbeträge mit je eigenen
Auflagen auf (z. B. Santander BestGiro: 50 € nur für die Kontoeröffnung, 250 €
nur für den Kontowechselservice). Wer einen aufwendigen Teilbetrag bewusst
nicht mitnehmen will, konnte bisher nicht erkennen, welche Bedingungen dafür
überhaupt nötig sind und welche zum ganzen Angebot gehören.

- Jede Bedingung trägt jetzt ein optionales Feld **`gilt_fuer`**: den Label der
  Teilprämie, die sie freischaltet (z. B. „250 € für den Kontowechselservice").
  Die KI-Extraktion füllt es nur, wenn sich die Prämie in Teilbeträge mit je
  eigenen Auflagen zerlegt; Grundvoraussetzungen fürs ganze Angebot (Neukunde
  sein, Konto online eröffnen) bleiben ohne Label.
- Auf der Vorschlagskarte und in der Deal-Detailansicht erscheint diese
  Zuordnung als dezenter Hinweis („nur für 250 € für den Kontowechselservice")
  unter der jeweiligen Bedingung. Beim Übernehmen wandert der Label über die
  Vorschau bis zur angelegten Bedingung mit.
- Neue Datenbank-Migration `0017` ergänzt die Spalte `gilt_fuer` auf
  `bedingungen` und `vorschlag_bedingungen`.

## 2.32.0

KI-Deal-Finder erkennt jetzt deutlich mehr Bedingungen - und stellt sie
strukturiert dar.

**Warum:** Bei Angeboten wie der awa7® Visa Kreditkarte tauchte auf der
Vorschlagskarte nur "1 Bedingung: Kontoeröffnung" auf, obwohl der Deal in
Wahrheit verlangt, die Karte *innerhalb von vier Wochen mindestens zweimal
für insgesamt 50 €* einzusetzen. Ursache war nicht das KI-Modell, sondern der
**Eingabetext**: dealdoktor und mydealz liefern im RSS-Feed pro Beitrag zwei
Felder - einen gekürzten Anreißer (`<description>`) und den vollständigen
Artikel (`<content:encoded>`). Der Finder las bisher nur den Anreißer, in dem
die eigentliche Auflage (Fußnoten, "Bonusbedingungen") gar nicht steht.

- **Volltext statt Anreißer:** `finder/quellen.py` bevorzugt jetzt
  `<content:encoded>` und fällt nur, wenn es fehlt, auf `<description>`
  zurück. Damit sieht die KI-Extraktion die kompletten Bonusbedingungen.
  Nebenwirkung: Der Rohtext ändert sich, weshalb bereits gecachte Funde beim
  nächsten Lauf **einmalig neu analysiert** werden (danach wie gewohnt aus dem
  Cache).
- **Bessere Prompts:** Der Extraktions-Prompt fordert nun ausdrücklich *alle*
  Bedingungen inklusive Fußnoten/Kleingedrucktem, verlangt die konkreten
  Zahlen (Anzahl, Betrag, Frist) wörtlich in der Beschreibung und weist an,
  abgelaufene Alt-Aktionen sowie fremde, nur nebenbei verlinkte Deals zu
  ignorieren. Der Themen-Check bewertet ebenfalls nur noch das Hauptangebot.
  Die beiden Websuche-Prompts (Kündigungsweg, Kunden-werben-Kunden) bevorzugen
  jetzt offizielle Quellen bzw. die konkrete Programm-Seite.
- **Strukturierte Bedingungen:** Jede Bedingung trägt jetzt optionale
  Kennzahlen (Anzahl, Betrag in €, Frist in Wochen). Auf der Vorschlagskarte
  und in der Deal-Detailansicht erscheinen sie als kompakte Kurzform
  ("2× · 50 € · 4 Wochen"); beim Übernehmen wandern sie über die Vorschau bis
  zur angelegten Bedingung mit. Die Freitext-Beschreibung bleibt die
  verbindliche Quelle - fehlt eine Kennzahl im Angebot, bleibt sie leer
  (kein geratener Wert).
- Neue Datenbank-Migration `0016` ergänzt die Spalten `anzahl`,
  `betrag_euro` und `frist_wochen` auf `bedingungen` und
  `vorschlag_bedingungen`.

## 2.31.0

Erwachsene werden jetzt auch von reinen Kinderdeals ausgeschlossen -
symmetrisch zur bisherigen Regel für Kinder bei Erwachsenen-Deals - und
lassen sich über einen einklappbaren Button ergänzen.

- Bisher schloss die Fachlogik nur Minderjährige von reinen
  Erwachsenen-Angeboten aus; umgekehrt bekamen Erwachsene auch einen echten
  Kinderdeal (z. B. ein Junior-Depot) ganz normal vorgeschlagen, weil die
  Bewertung selbst keine Altersprüfung kennt. Jetzt gilt dieselbe Prüfung in
  beide Richtungen (`_ist_anwendbar`): ein Kinderdeal bekommt nur
  minderjährige Inhaber, ein reines Erwachsenen-Angebot nur volljährige -
  jeweils inklusive der automatischen Bereinigung stehen gebliebener
  Alt-Zeilen (inline und im pauschalen Vorablauf, vormals nur für Kinder).
- Der "Für wen übernehmen?"-Dialog zeigt die dadurch ausgeschlossene Gruppe
  nicht mehr direkt als Checkbox, sondern hinter einem einklappbaren
  **"+ Kinder"**- bzw. **"+ Eltern"**-Button - Übernehmen bleibt damit
  bewusst möglich, drängt sich aber nicht mehr auf.

## 2.30.1

Keine Verhaltensänderung, nur zusätzliche Testabsicherung: bestätigt per
Test, dass ein reiner Erwachsenen-Deal nach Übernahme durch beide
Erwachsenen vollständig aus den Vorschlägen verschwindet - sowohl bei nur
den Erwachsenen als auch mit beiden Kindern zusätzlich über "trotzdem
hinzufügen" (2.30.0).

## 2.30.0

"Für wen übernehmen?"-Dialog: ausgeschlossene Kinder trotzdem hinzufügen
können.

- Ein minderjähriger Inhaber ohne eigene Zeile zu einem Fund (weil das
  Angebot laut KI-Extraktion kein Kinderdeal ist, siehe 2.28.0/2.29.0) war
  bisher endgültig außen vor - stellt sich die automatische Einschätzung im
  Einzelfall als falsch heraus, gab es keinen Weg zurück außer über die neue
  Inhaber-Seite oder direkten Datenbankzugriff.
- Der Dialog zeigt jetzt unterhalb der vorgeschlagenen Personen zusätzlich
  alle minderjährigen Inhaber ohne eigene Zeile zu diesem Fund als
  **"trotzdem hinzufügen"**-Option (unangehakt). Wird eine davon ausgewählt
  und übernommen, entsteht für sie ein Deal mit denselben Prämien-/
  Bedingungen-/Aufgaben-Angaben wie für die übrigen ausgewählten Personen -
  Bank, Kontoart und Prämienbetrag werden vom ersten ausgewählten Mitglied
  übernommen.

## 2.29.0

Neue Seite **Inhaber**: einzige Stelle, an der sich "minderjährig" setzen
lässt.

- Bisher gab es dafür keine Oberfläche - ein neuer Inhaber entsteht
  automatisch beim Anlegen des ersten Deals für diesen Namen
  (`helpers.get_or_create_inhaber`) und gilt dabei immer als erwachsen, egal
  ob es sich tatsächlich um ein Kind handelt. Ergebnis: die ganze
  Kinder-Logik aus 2.28.0 (Kinder nur bei Kinderdeals auswählbar, Karte
  verschwindet nach Übernahme durch alle Erwachsenen) griff für ein so
  angelegtes Kind nie, weil die App es intern von einem Erwachsenen gar
  nicht unterscheiden konnte - im "Übernehmen"-Dialog blieben alle
  Haushaltsmitglieder gleichberechtigt und vorausgewählt.
- Über "Mehr → Inhaber" lässt sich jetzt für jedes Haushaltsmitglied ein
  Häkchen "minderjährig" setzen und mit einem gemeinsamen
  Speichern-Button übernehmen. Wirkt sofort auf neue Vorschläge sowie beim
  nächsten Lauf auf schon bestehende (siehe 2.28.0).

## 2.28.0

Kinder in Vorschlags-Gruppen: nur noch auswählbar, wenn sie wirklich
zutreffen, und verworfene Vorschläge lassen sich doch noch übernehmen.

- Ein minderjähriger Inhaber wird einem Angebot seit 2.24.0 nur noch
  vorgeschlagen, wenn es laut KI-Extraktion (auch) für Kinder abschließbar
  ist. Bereits vorher angelegte, noch offene Kinder-Zeilen zu reinen
  Erwachsenen-Deals blieben davon aber unberührt und hingen für immer offen:
  im "Übernehmen"-Dialog standen weiterhin alle Haushaltsmitglieder inkl.
  Kinder, und selbst nachdem alle Erwachsenen übernommen hatten, blieb die
  Vorschlags-Karte wegen der liegen gebliebenen Kinder-Zeile sichtbar. Der
  Lauf räumt eine solche Alt-Zeile jetzt automatisch weg, sobald er
  feststellt, dass sie für dieses Kind gar nicht zutrifft - sowohl beim
  Verarbeiten desselben Funds als auch pauschal vorab für Funde, die gar
  nicht mehr erneut geladen werden (z.B. weil der Deal inzwischen abgelaufen
  ist), rein anhand des schon vorhandenen lokalen Caches, ohne neuen
  API-Aufruf. Die Zeile wird dabei **gelöscht statt verworfen** - für ein
  Kind bei einem reinen Erwachsenen-Angebot ist weder Übernehmen noch
  Verwerfen eine sinnvolle Handlung, das Angebot gilt schlicht nicht.
- Jede Karte in der "Verworfen"-Sektion zeigt jetzt zusätzlich, für welche(n)
  Inhaber der Fund verworfen wurde, und hat einen **"Doch
  übernehmen"**-Button - bewusstes Überstimmen einer eigenen
  Fehlentscheidung (z.B. ein Vorschlag, der nur verworfen wurde, um eine
  lästig offen bleibende Karte loszuwerden, obwohl der Deal eigentlich
  zutraf), genau wie "Trotzdem übernehmen" bereits bei automatisch
  abgelehnten Funden funktioniert. Ein automatisch (s.o.) bereinigter
  Kinder-Vorschlag taucht dort nicht auf, weil er gelöscht statt verworfen
  wird.

## 2.27.1

Zwei Anpassungen am nächtlichen Kündigungshinweis-Batch (siehe 2.27.0):

- Läuft jetzt um **02:00 Uhr** statt 05:00 Uhr.
- Neue eigene Option `kuendigung_hinweise_batch_aktiv`, um ihn unabhängig
  vom KI-Deal-Finder ein-/auszuschalten - bisher hing er an
  `taeglicher_lauf_aktiv` und ließ sich nicht getrennt deaktivieren.

## 2.27.0

Kündigungsweg-Recherche komplett vom Anlegen eines Deals entkoppelt: der
API-Aufruf lief bisher überall dort synchron mit, wo ein Deal entsteht
(Formular, JSON-Import, Übernehmen eines Vorschlags) und konnte für eine
noch nie recherchierte Bank+Kontoart-Kombination spürbar verzögern (der
DB-Cache greift erst ab dem zweiten Mal). Jetzt prüft das Anlegen nur noch
die feste Tabelle (kostenlos, sofort) - findet sie nichts, bleibt das Feld
zunächst leer.

Stattdessen läuft nachts um 05:00 Uhr (eine Stunde vor dem KI-Deal-Finder)
ein neuer Batch, der für alle offenen Deals ohne Kündigungshinweis einen
nachträgt: zuerst wieder die feste Tabelle, sonst per KI-Websuche mit
demselben Cache wie bisher - eine Bank+Kontoart-Kombination wird dabei über
alle betroffenen Deals hinweg nur einmal recherchiert. Stornierte Deals
werden übersprungen, ein bereits gesetzter oder von Hand eingetragener
Hinweis nie überschrieben. Steuerbar über dieselbe Option wie der
KI-Deal-Finder (`taeglicher_lauf_aktiv`).

## 2.26.1

"Übernehmen" hing beim Klick auf "Jetzt anlegen" trotz der Hintergrund-KwK-
Recherche (siehe 2.24.1) weiterhin spürbar - Ursache war eine zweite, bisher
unangetastete synchrone KI-Websuche: die Kündigungsweg-Recherche
(helpers.kuendigung_vorschlag), die für jede noch nie recherchierte
Bank+Kontoart-Kombination ganz ohne Zeitlimit lief (ihr DB-Cache greift erst
ab dem zweiten Mal). Läuft jetzt wie die KwK-Recherche schon beim Öffnen der
Vorschau im Hintergrund (siehe uebernehmen_vorschau), statt erst beim
Bestätigen synchron zu starten. Beide Recherchen teilen sich außerdem ein
gemeinsames Zeitbudget von jetzt 2 Sekunden (vorher 4 Sekunden nur für KwK)
- die Wartezeiten addieren sich nicht, "Übernehmen" wartet also insgesamt
nie länger als 2 Sekunden auf beide zusammen. Ist die Kündigungsweg-
Recherche dann noch nicht fertig oder findet nichts Verlässliches, bleibt
das Feld einfach leer (wie bisher schon bei fehlendem API-Key).

## 2.26.0

Deal bearbeiten (Todoist "Ki/Prämien webapp", Prio 1): ein Speichern-Button
statt vieler.

- Die Bearbeiten-Seite eines Deals hatte bisher für jede Prämien-,
  Bedingungen- und Aufgaben-Zeile einen eigenen "Speichern"-Button, dazu
  einen weiteren für die Kontodaten - leicht zu übersehen, wenn nach einer
  Änderung an mehreren Stellen nicht überall gespeichert wurde. Jetzt hängen
  Kontodaten, Kündigung, Steuer/Notiz sowie alle Prämien-/Bedingungen-/
  Aufgaben-Zeilen an einem gemeinsamen Formular mit **einem** Speichern-Button
  ganz unten, der alles auf einmal sichert. Zeilen hinzufügen/löschen bleibt
  weiterhin sofort wirksam (kein Speichern nötig). Links sowie Stornieren/
  Löschen bleiben unverändert eigene, sofort wirksame Aktionen.

## 2.25.0

Vier kleinere Verbesserungen (Todoist "Ki/Prämien webapp", Prio 4):

- **Test-Benachrichtigung:** Auf der Vorschläge-Seite gibt es unter
  "Weitere Aktionen" jetzt einen Button "Test-Benachrichtigung senden" -
  schickt sofort eine Testnachricht an die konfigurierten Geräte, unabhängig
  vom täglichen Lauf und ohne dass dafür erst ein neuer Fund auftauchen
  muss. So lässt sich die Konfiguration (`benachrichtigungsgeraete` etc.)
  gezielt prüfen ("Funktioniert die Benachrichtigung?"), statt bis zum
  nächsten echten Fund oder 06:00 Uhr zu warten. Das Ergebnis (angekommen
  oder nicht) wird direkt auf der Seite angezeigt.
- **mydealz-Feed "konto-kreditkarten" ergänzt:** Die Add-on-Option
  `mydealz_gruppe` akzeptiert jetzt wie `dealdoktor_feed_url` mehrere
  kommagetrennte Gruppen statt nur einer einzigen. Vorgabe ist jetzt
  `vertraege-finanzen,konto-kreditkarten` statt nur `vertraege-finanzen` -
  der KI-Deal-Finder deckt damit zusätzlich die mydealz-Gruppe
  "Konto/Kreditkarten" ab. Eine nicht erreichbare Gruppe blockiert die
  anderen nicht (gleiches Verhalten wie bei den dealdoktor-Feeds).
- **Vollständigkeits-Seite ohne erledigte Deals:** Abgeschlossene Deals
  (storniert oder bestätigt gekündigt) tauchen auf `/completeness` nicht
  mehr auf und zählen auch nicht mehr mit - an ihren Daten ändert sich
  nichts mehr, sie gehörten dort nicht mehr hin und verwässerten den
  "gepflegt"-Anteil unnötig.
- **"KwK möglich?" auch bei manueller Anlage:** Schlägt die automatische
  Kunden-wirbt-Kunden-Recherche beim manuellen Anlegen eines Deals fehl
  (Formular `/deals/new` or JSON-Import), legt die App jetzt wie beim
  Übernehmen eines Vorschlags eine Erinnerungs-Aufgabe "KwK möglich?
  Kunden-wirbt-Kunden-Programm manuell prüfen." an, statt den Fehlschlag
  stillschweigend zu verwerfen.

## 2.24.5

Die Übernehmen-Vorschau (siehe 2.24.1) zeigte bisher nur Bank und Kontoart
editierbar an, alle übrigen Felder read-only. Auf Nutzerwunsch jetzt genauer
abgestimmt:

- Bank, Inhaber und Kontoart werden weiterhin angezeigt, aber nur noch
  read-only (auch Bank/Kontoart waren zwischenzeitlich editierbar, das ist
  jetzt zurückgenommen) - sie bestimmen u. a., ob jemand als Neukunde gilt,
  und sollen unverändert aus der KI-Extraktion stammen.
- Stattdessen jetzt editierbar: Kündbar ab, Kommentar, sowie Prämien
  (Quelle/Betrag/erwartete Auszahlung/erhalten), Bedingungen (Beschreibung/
  fällig bis), freie Aufgaben (neu hinzufügbar) und Links (Bezeichnung/URL) -
  jeweils als Zeilen mit ein paar zusätzlichen leeren Zeilen zum Ergänzen.
  Alle anderen Detailfelder der normalen Deal-Seite (Kontonummer,
  Zugangsdaten, weitere Kündigungsfelder, Freibetrag, Prämien auf Sparkonto)
  werden auf dieser Seite gar nicht erst angezeigt, da sie bei KI-Vorschlägen
  ohnehin nie befüllt sind.

## 2.24.3

Fehlerbehebung Deal-Detailansicht (siehe 2.24.0): lange Werte wie die
Kündigungs-Anweisungen samt Link liefen über den rechten Kartenrand hinaus,
statt innerhalb des Feldes umzubrechen - Ursache war eine Flexbox-Falle
(Wert-Spalte hatte kein `min-width: 0`, wodurch sie sich nicht unter ihre
Inhaltsbreite schrumpfen ließ). Die Wert-Spalte bricht lange Wörter/Links
jetzt bei Bedarf um und bleibt sichtbar innerhalb der Karte.

## 2.24.2

Die vier Kacheln der "Vorschläge"-Übersicht auf der Startseite (Vorgeschlagen/
Zu prüfen/Abgelehnt/Verworfen, siehe 2.24.0) brachen auf schmalen
Bildschirmen (Handy) in zwei Zeilen um, weil sie dieselbe Flex-Regel wie die
sechsteilige Pipeline-Kachel nutzten, die absichtlich umbricht. Die
Vorschläge-Kachel hat jetzt eine eigene Regel (`pipe-4`), die alle vier
Segmente per `flex-wrap: nowrap` in einer Zeile hält und Schrift/Abstände
dafür etwas verkleinert - die sechsteilige Pipeline-Kachel bleibt unverändert
zweizeilig.

## 2.24.1

Vier Verbesserungen am "Übernehmen"-Ablauf für KI-Vorschläge:

- Im Übernehmen-Dialog sind jetzt standardmäßig nur erwachsene Inhaber
  angehakt - ein minderjähriger Inhaber taucht als Option nur auf, wenn das
  Angebot laut KI-Extraktion überhaupt für Kinder geeignet ist, wurde bisher
  aber trotzdem automatisch mitausgewählt. Jetzt muss man ihn bewusst
  anhaken, damit nicht versehentlich ein Deal für ein Kind mit übernommen
  wird.
- Neu angelegte Bedingungen starten jetzt immer unabgehakt ("nicht
  erfüllt"), auch beim Übernehmen eines Vorschlags. Bisher konnte die
  KI-Einschätzung einer Bedingung ("erfüllt") direkt in den fertigen Deal
  übernommen werden, ohne dass sie/er das je bestätigt hat - eine
  Einschätzung ist keine bestätigte Erfüllung.
- "Übernehmen" konnte bei mehreren ausgewählten Inhabern spürbar hängen: die
  Kunden-wirbt-Kunden-Recherche (KI-Websuche ohne Zeitlimit) lief bisher
  synchron und pro Inhaber einzeln. Sie läuft jetzt einmal je Bank+Kontoart
  im Hintergrund, während die neue Vorschau (siehe nächster Punkt) offen
  ist; wartet beim Bestätigen höchstens noch 4 Sekunden auf das Ergebnis und
  legt sonst statt eines Hinweis-Banners direkt eine Erinnerungs-Aufgabe
  "KwK möglich?" an.
- Vor dem eigentlichen Anlegen zeigt "Übernehmen" jetzt zunächst eine
  Vorschau mit Bank und Kontoart in einem Bearbeitungsformular - Felder, die
  für alle ausgewählten Inhaber ohnehin identisch sind (derselbe Fund).
  Prämien und Bedingungen bleiben unverändert aus dem Vorschlag und werden
  nur zur Kontrolle mit angezeigt. Erst das Bestätigen dieser Vorschau legt
  die Deals wirklich an.

## 2.24.0

Sechs kleinere Verbesserungen an Vorschläge, Deals und ToDos:

- **Verwerfen behält den Filter:** Wird ein Vorschlag aus einer gefilterten
  Ansicht heraus (z. B. nur Quelle "mydealz", Status "zu prüfen") verworfen,
  führt der Redirect jetzt in dieselbe gefilterte Ansicht zurück statt die
  Filterleiste unbemerkt zurückzusetzen. Betrifft sowohl das Verwerfen
  einzelner Vorschläge als auch "Alle verwerfen" bei Duplikat-Kacheln.
- **Übersicht zeigt alle vier Vorschläge-Zahlen:** Die Kachel "Vorschläge"
  auf der Startseite fasste "Automatisch abgelehnt" und "Verworfen" bisher
  zu einer Zahl zusammen. Jetzt stehen dort wie auf der Vorschläge-Seite
  selbst vier eigene Segmente (Vorgeschlagen, Zu prüfen, Abgelehnt,
  Verworfen), jedes verlinkt auf die passend gefilterte Ansicht.
- **Automatische Aufgabe "Spartanien Tracking überprüfen":** Sobald ein Deal
  eine Prämie mit Quelle "Spartanien" trägt - egal ob per KI-Vorschlag
  übernommen, per JSON importiert, manuell angelegt oder nachträglich
  hinzugefügt/geändert - legt die App automatisch diese Aufgabe an (einmalig,
  keine Duplikate bei mehreren Spartanien-Prämien am selben Deal).
- **Deal-Detailansicht vor dem Bearbeiten:** Ein Klick auf einen Deal in der
  Deals-Liste öffnet jetzt zuerst eine Nur-Lese-Übersicht aller erfassten
  Daten (Konto, Kündigung, Prämien, Bedingungen, Aufgaben, Links) statt
  direkt das Bearbeiten-Formular - mit eigenem "Bearbeiten"-Button, wenn
  wirklich etwas geändert werden soll. Verhindert versehentliche Änderungen
  beim bloßen Nachschauen.
- **Neuer Verwerfen-Grund "Nicht anwendbar":** Ergänzt die bisherigen vier
  Gründe (Duplikat, Bedingungen zu aufwendig, noch nicht wieder Neukunde,
  Prämie zu niedrig) für Fälle, die in keine der bestehenden Kategorien
  passen.
- **Prüfdatum bei "Auf Prämie warten":** Jede offene Prämie zeigt in der
  ToDo-Liste jetzt an, bis wann sie zuletzt/als nächstes auf Eingang geprüft
  wurde (Startwert: erwartetes Auszahlungsdatum, sonst heute) - ein Klick auf
  "+2 Wochen" schiebt das Datum weiter. Reiner Merkposten fürs
  Prämien-Hopping, damit klar bleibt, welche Prämie schon gecheckt wurde und
  welche als nächstes dran ist.

## 2.23.3

Fehlerbehebung: bei aktivem Status-Filter (z. B. nur "Zu prüfen") konnte
eine quellenübergreifende Duplikat-Kachel angezeigt werden, obwohl der
Chip darüber "0 zu prüfen" zeigte. Ursache: die Kachel-Liste wurde bei
aktivem Filter aus den nach Status vorgefilterten Einzel-Fundstellen neu
gebündelt, der Zähler-Chip dagegen aus der ungefilterten Bündelung (bester
Status je Deal gewinnt) - ein Deal mit einer besseren und einer
schlechteren Fundstelle zählte deshalb z. B. als "vorgeschlagen", tauchte
beim Filtern auf "zu prüfen" aber trotzdem mit den übrigen, schlechteren
Fundstellen als eigene Karte auf. Jetzt wird nur noch einmal gebündelt und
der Filter danach auf dasselbe Ergebnis angewendet - Zähler und
angezeigte Karten sind damit immer konsistent.

## 2.23.2

"Alle verwerfen" bei quellenübergreifend gebündelten Duplikat-Kacheln
(z. B. mydealz + Spartanien derselbe Deal) fragt jetzt wie beim einzelnen
Vorschlag per Dialog nach dem Grund (Mehrfachauswahl, "Duplikat"
voreingestellt) statt ihn fest auf "Duplikat" zu setzen - z. B. wenn beide
Fundstellen tatsächlich an einer zu niedrigen Prämie scheitern. Unverändert:
wählt man stattdessen über "Ausgewählte übernehmen" eine einzelne Fundstelle
aus, werden die übrigen weiterhin automatisch mit Grund "Duplikat" verworfen.

## 2.23.1

Neuer Grund "Prämie zu niedrig" bei den Verwerfen-Optionen (bisher:
Duplikat, Bedingungen zu aufwendig, noch nicht wieder Neukunde) - deckt
den Fall ab, dass ein Fund zwar durchgeht (z. B. knapp über der
Mindestprämie), sich aber trotzdem nicht lohnt.

## 2.23.0

Automatisch abgelehnte Vorschläge zeigen jetzt oben auf der Kachel, direkt
unter den Tags, gut sichtbar die konkrete(n) Begründung(en) (z. B. "Prämie
liegt unter der Mindestprämie", "Bedingung nicht erfüllbar: Gehaltseingang
nötig", "bereits Neukunde in der Sperrfrist") - bisher stand das nur
versteckt im "Übernehmen"-Dialog. Betrifft sowohl einzelne Vorschläge als
auch quellenübergreifend gebündelte Duplikat-Kacheln (mydealz + Spartanien
etc.); haben mehrere Empfänger einer Gruppe unterschiedliche Gründe (z. B.
Sperrfrist nur für eine Person), werden alle vereint gezeigt, doppelte
Gründe nur einmal.

## 2.22.2

Die Lauf-Zusammenfassungstabelle ("Letzter Lauf erfolgreich" aufgeklappt)
sprengte auf schmalen Handy-Bildschirmen die Breite - "SPARTANIEN" und
"DEALDOKTOR" liefen ins horizontale Scrollen. Auf Bildschirmen bis 600px
Breite heißen die Quellen-Spalten jetzt MD/SP/DD statt ausgeschrieben,
Abstände und Schrift sind enger, die Zeilenbeschriftung darf umbrechen -
auf größeren Bildschirmen unverändert die vollen Quellennamen. Keine
Änderung an den Zahlen selbst.

## 2.22.1

"Alle neu analysieren" und "Zurücksetzen" stecken jetzt standardmäßig
eingeklappt hinter einem neuen Dropdown "Weitere Aktionen" neben "Jetzt
suchen" - im Alltag wird praktisch nur "Jetzt suchen" gebraucht, die beiden
anderen sind seltener nötig und lösen bei Fehlklick teuren Neu-Abgleich
bzw. unwiderrufliches Löschen aus. Keine Verhaltensänderung an den Buttons
selbst, nur an ihrer Sichtbarkeit.

## 2.22.0

"Jetzt suchen" und "Alle neu analysieren" liefen bisher synchron im
Request - bei vielen Funden dauerte das spürbar, ohne dass währenddessen
irgendein Feedback sichtbar war. Beide Buttons starten den Lauf jetzt in
einem Hintergrund-Thread und laden die Seite danach automatisch neu: der
grüne Status-Text zeigt sofort orange "Suche läuft ..." mit dem neuen
Zeitstempel an, die Seite lädt alle drei Sekunden neu und zeigt automatisch
das fertige Ergebnis, sobald der Lauf durch ist. Ein zeitgleicher Klick auf
beide Buttons oder ein Zusammentreffen mit dem geplanten 06:00-Lauf startet
keinen zweiten parallelen Lauf mehr (gemeinsame Sperre), da zwei gleichzeitige
Läufe sonst konkurrierend in dieselbe SQLite-Datenbank geschrieben hätten.
Außerdem entfernt: das Wort "Details" beim aufklappbaren Status-Text - der
grüne/orange Text selbst ist bereits der Klick-Bereich zum Auf-/Zuklappen.

## 2.21.0

Der KI-Deal-Finder liest bei dealdoktor jetzt zusätzlich zur Rubrik
"Bonus-Deals" auch die Themenwelt "Banken & Versicherung"
(`https://www.dealdoktor.de/themenwelten/banken-versicherung/feed/`) - dort
laufen teils andere Konto-/Depot-/Versicherungs-Prämien auf, die im
Bonus-Deals-Feed nicht auftauchen. Die Add-on-Option `dealdoktor_feed_url`
akzeptiert dafür jetzt mehrere, durch Komma getrennte Feed-URLs (analog zu
`benachrichtigungsgeraete`) statt nur einer einzelnen - bestehende
Installationen mit einer einzelnen URL laufen unverändert weiter. Fällt
einer der Feeds aus (z. B. geändertes URL-Schema), wird nur dieser eine
übersprungen, die übrigen Quellen laufen normal weiter.

## 2.20.3

Klarstellung: the Dialog von "Zurücksetzen" hieß "...und neu starten?" und
sprach von "danach beginnt 'Jetzt suchen' komplett frisch" - das ließ sich
so lesen, als würde der Button selbst eine neue Suche anstoßen. Tatsächlich
löscht er nur (kein Aufruf des Finder-Laufs) - der Dialogtitel heißt jetzt
schlicht "Alle Vorschläge löschen?" und der Text sagt ausdrücklich, dass
danach zusätzlich "Jetzt suchen" geklickt werden muss. Keine
Verhaltensänderung.

## 2.20.2

Klarstellung: der Bestätigungsdialog von "Zurücksetzen" im Vorschläge-Tab
sprach nur von "offen oder manuell verworfen" - das ließ sich missverstehen,
als würden "zu prüfen" und "automatisch abgelehnt" nicht mitgelöscht.
Tatsächlich löscht die Funktion schon immer alle vier nicht-übernommenen
Status, der Text nennt sie jetzt einzeln. Keine Verhaltensänderung, nur
Text/Doku klargestellt und mit einem Test abgesichert, der ausdrücklich
alle vier Status abdeckt.

## 2.20.1

Fehlerbehebung: der JSON-Import (auch beim Übernehmen eines
KI-Deal-Finder-Vorschlags) kannte bisher kein `freibetrag_jahr` - ein
importierter Freibetrag landete deshalb ohne Jahresangabe in der Datenbank
und erschien in der Freibetrag-Übersicht in keiner der beiden Jahresspalten,
war also praktisch unsichtbar, bis man ihn einmal manuell auf der
Bearbeiten-Seite nachträgt. Der JSON-Import setzt jetzt - wie die
Bearbeiten-Seite schon immer - bei einem gesetzten Freibetrag ohne
Jahresangabe automatisch das laufende Jahr.

## 2.20.0

**Kunden-wirbt-Kunden-Recherche.** Beim Anlegen eines Deals (Formular,
JSON-Import oder aus dem KI-Deal-Finder übernommen) prüft die App
zusätzlich - nur mit konfiguriertem Anthropic-API-Key - per Websuche, ob die
Bank für diese Kontoart ein "Kunden wirbt Kunden"-Programm anbietet.

- Wird eines gefunden, legt die App automatisch eine **Aufgabe** unter "Zu
  erledigen" an sowie einen **Link** zur zugehörigen Seite der Bank in den
  Deal-Links.
- Bewusst **ohne Cache** (anders als die Kündigungsweg-Recherche):
  Empfehlungsprogramme sind oft befristete Marketing-Aktionen, die sich
  häufiger ändern als ein Kündigungsweg - ein veraltetes "gibt es nicht"
  wäre riskanter als der zusätzliche API-Aufruf pro neu angelegtem Deal.
- Schlägt die Recherche selbst fehl (z. B. kein auswertbares Ergebnis von
  der KI-Websuche), blockiert das die Deal-Anlage **nicht** - beim
  Übernehmen eines KI-Deal-Finder-Vorschlags erscheint dann ein Hinweis im
  Vorschläge-Tab, das Empfehlungsprogramm bei Interesse manuell zu prüfen.

## 2.19.0

**Strikterer Schutz vor Duplikaten und unnötigen API-Kosten.** Existiert für
eine Quelle-URL schon ein Vorschlag (für irgendeinen Inhaber, egal welcher
Status), gilt sie jetzt dauerhaft als geprüft: geringfügig schwankender
Rohtext derselben URL (z. B. Kommentar-/Bewertungszahlen im RSS-Feed) löst
keinen erneuten API-Aufruf mehr aus - selbst dann nicht, wenn sich das
Angebot dabei tatsächlich ändert (z. B. eine höhere Prämie oder andere
Bedingungen). Bewusste Entscheidung: zuverlässig keine Duplikate und keine
unnötigen API-Kosten mehr, zulasten davon, eine echte spätere Änderung am
selben Angebot nicht mehr automatisch mitzubekommen. **"Alle neu
analysieren"** überstimmt das weiterhin gezielt und erzwingt eine frische
Prüfung.

**Neuer Button "Zurücksetzen"** im Vorschläge-Tab: löscht unwiderruflich
alle noch nicht übernommenen Vorschläge (offen oder manuell verworfen)
sowie den Rohtext-Cache, damit "Jetzt suchen" wieder komplett frisch
beginnt - z. B. um nach einer Häufung von Duplikaten sauber neu zu starten.
Bereits übernommene Vorschläge (schon echte Deals) bleiben davon unberührt.

## 2.18.1

Fehlerbehebung: derselbe mydealz-/Spartanien-/DealDoktor-Link konnte über die
Zeit mehrfach als eigener Vorschlag auftauchen (sichtbar u.a. als mehrere
gleichlautende Quellen-Einträge mit identischem "Deal öffnen"-Link in einer
Duplikat-Karte). Ursache: schwankt der Rohtext derselben Quelle-URL
geringfügig (z.B. Kommentar-/Bewertungszahlen im RSS-Feed), löst das eine
erneute KI-Extraktion aus, die eine inhaltlich gleiche Bedingung nicht immer
wortgleich formuliert - das allein zählte bisher als "geänderter Fund" und
erzeugte fälschlich einen weiteren Datensatz. Die Dedup-Prüfung
berücksichtigt bei den Bedingungen jetzt nur noch Anzahl und Einschätzung
(erfüllt/zu prüfen/nicht erfüllt), nicht mehr den exakten Wortlaut - eine
wirklich geänderte Bedingung erzeugt weiterhin bewusst einen neuen Vorschlag.

Bereits entstandene doppelte Datensätze aus der Vergangenheit werden davon
nicht rückwirkend bereinigt - lassen sich aber über die Duplikat-Karte
(Version 2.16.0) einmalig per "Alle verwerfen" aufräumen.

## 2.18.0

**Täglicher Lauf abschaltbar.** Der automatische KI-Deal-Finder-Lauf um
06:00 Uhr lässt sich jetzt über die neue Add-on-Option
`taeglicher_lauf_aktiv` deaktivieren - z. B. um API-Kosten zu vermeiden, wenn
der Lauf ausschließlich manuell über "Jetzt suchen" angestoßen werden soll.

## 2.17.0

**Dritte Deal-Quelle: DealDoktor.** Der KI-Deal-Finder durchsucht jetzt
zusätzlich zu mydealz und Spartanien auch DealDoktor - über den offiziellen
WordPress-RSS-Feed (Standard: Rubrik „Bonus-Deals"), also den gleichen
stabilen Weg wie mydealz, ohne HTML-Scraping.

- **Neue Add-on-Option `dealdoktor_feed_url`** (Standard
  `https://www.dealdoktor.de/bonus-deals/feed/`) - hier lässt sich bei Bedarf
  ein anderer DealDoktor-Feed (z. B. eine andere Kategorie) hinterlegen.
- **Prämien-Quelle:** DealDoktor-Funde verlinken auf das Angebot der Bank -
  die Prämie wird deshalb (wie bei mydealz) standardmäßig der **Bank** als
  Geber zugeordnet, nicht dem Portal.
- Die Lauf-Statistik im Tab **Vorschläge** und der Quelle-Filter zeigen
  DealDoktor as eigene Spalte bzw. Auswahl.

## 2.16.0

**Quellenübergreifende Duplikat-Erkennung im KI-Deal-Finder.** Meldet eine
Bank+Kontoart-Kombination in mehreren unabhängigen Fundstellen (z. B. einmal
auf mydealz, einmal auf Spartanien), erscheint jetzt eine gemeinsame
Duplikat-Karte statt mehrerer einzelner Vorschlags-Karten - funktioniert für
beliebig viele beteiligte Quellen, nicht nur mydealz/Spartanien.

- Jede Fundstelle steht in der Karte mit eigener Prämienhöhe, Sperrfrist und
  Link zur Auswahl (Radio-Buttons) - die Prämie selbst ist bewusst kein
  Erkennungskriterium, da sie sich je Quelle unterscheiden kann.
- **"Ausgewählte übernehmen"** übernimmt die gewählte Version und verwirft
  die übrigen Fundstellen automatisch mit Grund "Duplikat" - kein separater
  Bestätigungsschritt nötig.
- **"Alle verwerfen"** lehnt die ganze Gruppe auf einmal ab, falls keine der
  gefundenen Versionen passt.
- Die Zähler-Chips ("vorgeschlagen", "zu prüfen", "abgelehnt") zählen eine
  Duplikat-Gruppe wie bisher schon bei mehreren Inhabern nur einmal, nicht je
  Fundstelle einzeln.

## 2.15.0

Notify-Konfiguration überarbeitet: mehrere Geräte statt nur eines möglich.

- **Add-on-Option umbenannt** von `notify_dienst` in `benachrichtigungsgeraete`
  (angezeigt als **"Benachrichtigungsgeräte"** in der Home-Assistant-
  Konfiguration, inkl. Erklärungstext, wie das Feld auszufüllen ist).
  ⚠️ Da sich der interne Schlüssel geändert hat, übernimmt Home Assistant
  einen zuvor unter `notify_dienst` gesetzten Wert **nicht** automatisch -
  bitte nach dem Update einmalig unter Einstellungen des Add-ons neu
  eintragen.
- **Mehrere Geräte gleichzeitig möglich:** Gerätenamen durch Komma getrennt
  in dasselbe Feld eintragen, z. B. `mobile_app_pixel_8,
  mobile_app_iphone_anna`. Jedes konfigurierte Gerät wird einzeln
  benachrichtigt; schlägt der Versand an eines fehl (z. B. Tippfehler),
  bekommen die übrigen Geräte die Benachrichtigung trotzdem.

## 2.14.0

**Neue Option `demo_modus`.** Zeigt die App mit frei erfundenen Testdaten
statt der echten - zum Vorführen, ohne echte Daten offenzulegen. Läuft auf
einer eigenen Datenbankdatei, die bei jedem Start frisch aus denselben
Testdaten neu aufgebaut wird; die echten Daten werden dabei nie berührt.
Ein Hinweisbalken oben in der App macht den Demo-Modus jederzeit sichtbar,
und der KI-Deal-Finder (Hintergrundlauf und manuelle Buttons) bleibt dabei
komplett deaktiviert, damit auch bei hinterlegtem API-Key keine echten
Anfragen ausgelöst werden.

## 2.13.0

Die vier Zähler-Chips oberhalb der Vorschläge-Liste ("vorgeschlagen",
"zu prüfen", "abgelehnt") sind jetzt klickbar und filtern direkt auf den
jeweiligen Status - die passende Sektion klappt dabei automatisch auf.

- **Neuer vierter Chip "Verworfen".** Bisher gab es keine Möglichkeit,
  gezielt nach manuell verworfenen Vorschlägen zu filtern - jetzt über den
  Chip oder die Status-Filterleiste (neue Option "Verworfen").
- Die Chips zeigen dabei immer die **Gesamtzahl** je Status (unter
  Berücksichtigung von Quelle/Typ), unabhängig vom gerade aktiven
  Status-Filter - vorher zeigten sie z. B. "0 vorgeschlagen", sobald nach
  einem anderen Status gefiltert wurde.

## 2.12.2

Fehlerbehebung: der Bestätigungsdialog von "Alle neu analysieren" blieb
sichtbar offen stehen, solange die Anfrage lief (kann je nach Anzahl der
Funde eine Weile dauern) - wirkte dadurch wie eingefroren. Der Dialog
schließt sich jetzt sofort bei Bestätigung, unabhängig davon, wie lange die
Anfrage im Hintergrund noch braucht.

## 2.12.1

Fehlerbehebung: ein Bank-Name mit leicht abweichender Schreibweise (z. B.
"SMARTBROKER" im Angebot vs. selbst als "Smart Broker" angelegt) ließ die
App fälschlich einen Neukunden-Deal statt einer bereits bestehenden
Kundenbeziehung erkennen. Der Abgleich ignoriert jetzt Groß-/
Kleinschreibung, Leerzeichen und Interpunktion - sowohl bei der
Sperrfrist-/Neukunden-Prüfung im KI-Deal-Finder als auch beim Übernehmen
eines Vorschlags (verhindert zusätzlich doppelte Bank-Datensätze für
dieselbe Bank).

Außerdem die Tabelle "Dieser Lauf je Quelle" überarbeitet: die
Abschnittsüberschrift entfällt, die vier Kategorien stehen wieder als
Zeilen mit mydealz/Spartanien/**Summe** als Spalten - passt jetzt ohne
horizontales Scrollen auf den Bildschirm.

## 2.12.0

Neuer Button **"Alle neu analysieren"** neben "Jetzt suchen" im
Vorschläge-Tab.

- Erzwingt für jeden aktuell gelisteten Fund einen frischen KI-Aufruf,
  auch wenn der Rohtext unverändert ist und normalerweise aus dem Cache
  bedient würde. Bestehende, noch offene Vorschläge werden dabei mit dem
  frischen Ergebnis überschrieben (z. B. um nachträglich eine
  Prämien-Aufschlüsselung zu bekommen, die es bei der ersten Prüfung noch
  nicht gab) - bereits übernommene oder verworfene Vorschläge bleiben
  unangetastet.
- Ein Klick öffnet zuerst einen Bestätigungsdialog, der auf die spürbar
  höheren API-Kosten hinweist; erst ein zweiter, expliziter Klick löst den
  Lauf aus.

## 2.11.0

Begründungspflicht beim manuellen Verwerfen eines Vorschlags. Enthält eine
Schema-Migration (neue Spalte `deal_vorschlaege.verwerfen_gruende`) - vorher
wird automatisch eine Sicherheitskopie angelegt.

- **Verwerfen öffnet jetzt einen Dialog** mit Mehrfachauswahl-Checkboxen für
  den Grund: **Duplikat**, **Bedingungen zu aufwendig**, **Noch nicht wieder
  Neukunde**. Ohne ausgewählten Grund lässt sich nicht verwerfen (client- und
  serverseitig abgesichert).
- **Manuell verworfene Vorschläge** erscheinen jetzt in einer eigenen,
  eingeklappten Sektion ganz unten im Vorschläge-Tab, mit den gewählten
  Gründen als Kennzeichnung - bisher waren sie komplett unsichtbar.

## 2.10.0

Weitere Überarbeitung der Vorschlags-Karten. Reine Anzeige-Änderung, keine
Migration.

- **Übernehmen als Dialog:** Ein Klick auf **Übernehmen** öffnet einen
  Dialog mit den Namen zum Auswählen und den zugehörigen Hinweisen je Person.
  In der Kachel selbst gibt es keine Checkboxen mehr.
- **Übernehmen-Button wird orange**, wenn es für einzelne Inhaber Hinweise
  gibt (abweichender Status oder Begründung), sonst grün.
- **Verwerfen** verwirft die ganze Karte (alle Namen), da die Einzelauswahl
  in den Übernehmen-Dialog gewandert ist.
- **Bedingungen sind immer sichtbar** (nicht mehr einklappbar).
- **Übernehmen / Verwerfen / Deal öffnen** stehen nebeneinander in einer Reihe.
- **Kontoart und "Auch für Kinder" wieder als Tags**.

## 2.9.0

Kompakteres, übersichtlicheres Design der Vorschlags-Karten mit mehr
Entscheidungs-Infos auf einen Blick. Reine Anzeige-Änderung, keine Migration.

- **Kompaktere Karten:** dichter Kopf (Bank + Kontoart als Untertitel +
  Prämie), Empfänger als umbrechende Zeile statt gestapelt, engere Abstände.
- **Mehr Infos sichtbar:** Fund-Datum und - falls vorhanden - Sperrfrist in
  einer Fakten-Zeile.
- **Bedingungen mit Ampel-Zusammenfassung:** eine Zeile zeigt Anzahl und
  Status ("alle erfüllbar" / "1 zu prüfen" / "nicht erfüllbar"); die volle
  Liste ist standardmäßig ausgeklappt und lässt sich einklappen.
- **"Deal öffnen" als Button** unten rechts, im Stil von Übernehmen/Verwerfen.
- **"Spartanien" wird durchgängig groß geschrieben** (Anzeige).

## 2.8.0

Übersichtlichere Vorschlags-Karten. Enthält eine Schema-Migration (neue
Tabelle `vorschlag_praemien`) - vorher wird automatisch eine Sicherheitskopie
angelegt.

- **Mehrere Teilprämien je Angebot werden einzeln ausgewiesen.** Setzt sich
  die Gesamtprämie aus mehreren Teilen mit unterschiedlichen Voraussetzungen
  zusammen (z. B. 50 EUR von Spartanien für die Kontoeröffnung plus 250 EUR
  von der Bank für den Kontowechselservice), zeigt die Karte jede Teilprämie
  mit Betrag, Geber und Bedingung. Beim Übernehmen entsteht daraus je
  Teilprämie ein Eintrag mit der richtigen Quelle (Spartanien/Bank). Bei nur
  einer Prämie bleibt die Karte schlicht wie bisher.
- **Einleitungstext im Vorschläge-Tab entfernt.**

Hinweis: Beides greift nur für **neu extrahierte** Angebote (neue Funde oder
solche mit geändertem Text). Bereits im Cache liegende Angebote behalten ihre
alte, einteilige Prämie, bis sich ihr Text ändert.

## 2.7.0

Vorschlags-Karten mit Direktlink und mehr Tags, sowie eine gezieltere
Behandlung von Angeboten für Minderjährige.

- **„Deal öffnen"-Link je Karte** (oben rechts) öffnet die zugehörige
  mydealz-/spartanien-Seite in einem neuen Browser-Tab.
- **Mehr Tags je Karte:** zusätzlich zur Quelle nun auch die Kontoart
  (z. B. Depot, Tagesgeld) und - falls zutreffend - „Auch für Kinder".
- **Kinder bekommen nur Kinderdeals vorgeschlagen.** Einem minderjährigem
  Inhaber wird ein Angebot nur noch dann vorgeschlagen, wenn es laut
  Angebotstext (auch) für Kinder abschließbar ist (z. B. Junior-Depot,
  Kinderkonto). Steht nichts dergleichen im Text, gilt der Deal als reines
  Erwachsenen-Angebot und das Kind erscheint gar nicht erst als Auswahl. Der
  frühere Filter/Tag „Kinderdepot" heißt jetzt „Für Kinder" bzw. „Auch für
  Kinder".

## 2.6.0

Die Statusanzeige im Vorschläge-Tab wurde überarbeitet, damit die Zahlen
nachvollziehbar zusammenpassen. Enthält eine Schema-Migration (acht neue
Zähler-Spalten auf `finder_laeufe`) - vorher wird automatisch eine
Sicherheitskopie angelegt.

- **Statuskarte ist jetzt einklappbar.** Standardmäßig steht nur noch
  „Letzter Lauf erfolgreich" mit Zeitpunkt; die Details erscheinen erst per
  Klick auf den Statustext.
- **Aufschlüsselung je Quelle als Tabelle.** Aufgeklappt zeigt eine kleine
  Tabelle je Quelle (mydealz, Spartanien), wie viele Funde neue Vorschläge,
  schon vorhanden, aktualisiert oder aussortiert (kein Bankdeal, doppelt,
  Fehler) waren. Jeder geladene Fund landet in genau einer Kategorie, die
  Summe je Quelle geht wieder auf die geladene Zahl auf - die frühere
  Verwirrung „oben 73, darunter 72" entfällt.
- **„Neue Vorschläge" zählt jetzt je Angebot, nicht je Inhaber.** Ein neuer
  Deal, der zu mehreren Inhabern passt, steht in der Liste als eine Karte
  und zählt entsprechend einmal - nicht mehr einmal pro Person.

## 2.5.1

Fehlerbehebung, die im echten Betrieb aufgefallen ist: mydealz-Läufe konnten
mit einem Datenbankfehler komplett abbrechen, sobald der Feed einen Deal
doppelt listete.

- **mydealz-RSS wird jetzt nach Link dedupliziert.** Listete der Feed
  denselben Deal zweimal (z. B. nach einem Bump), versuchte die App, zwei
  Cache-Einträge mit derselben (eindeutigen) Quelle-URL anzulegen - das
  brach den kompletten Lauf mit `UNIQUE constraint failed` ab, auch für
  alle anderen, unproblematischen Funde. Zusätzlich zur Behebung im
  RSS-Parser schützt eine zweite Sperre direkt im Lauf davor, dass ein
  doppelter Fund - unabhängig von der Ursache - je wieder den ganzen Lauf
  mitreißt.
- **Standard-URL für spartanien korrigiert** auf `https://www.spartanien.de/`
  (statt der nicht mehr existierenden Unterseite `/themen/bankprodukte/`) -
  betrifft nur Neuinstallationen ohne eigene Einstellung, wer die Option
  bereits manuell gesetzt hat, ist davon nicht betroffen.

## 2.5.0

Kündigungsweg-Recherche per KI, wenn die fest hinterlegte Tabelle keinen
Eintrag kennt. Enthält eine Schema-Migration (eine neue Tabelle, eine neue
Spalte auf `deals`) - vorher wird automatisch eine Sicherheitskopie angelegt.

- Findet die App beim Anlegen eines Deals keinen fest hinterlegten
  Kündigungsweg für Bank+Kontoart, recherchiert sie einmalig per
  Websuche (Claude, `web_search`-Tool) - nur mit konfiguriertem
  Anthropic-API-Key, sonst bleibt das Feld wie bisher leer.
- Das Ergebnis wird je Bank+Kontoart gecacht, um wiederholte API-Aufrufe zu
  vermeiden - dieselbe Idee wie beim KI-Deal-Finder-Cache.
- Ein KI-recherchierter Kündigungshinweis wird auf der Deal-Seite deutlich
  als **"KI-recherchiert, bitte prüfen"** markiert, da er - anders als die
  elf fest hinterlegten, von Hand geprüften Wege - ungeprüft ist. Die
  Markierung verschwindet, sobald der Hinweis von Hand bearbeitet wird.

## 2.4.0

Vorschläge-Tab: Filter, Dedup über Inhaber hinweg und Mehrfach-Übernehmen.
Keine Schema-Migration nötig.

- **spartanien-Parser an die echte Seitenstruktur angepasst.** Jede Karte
  ist ein `<article itemtype="http://schema.org/LocalBusiness">`
  (schema.org-Microdata) und verlinkt zusätzlich über einen unsichtbaren
  Anker ganz ohne Text - der bisherige Code nahm dessen leeren Titel und
  überspringt dadurch jede Karte. Titel, Link und Beschreibung werden jetzt
  gezielt aus `[itemprop="name"]`/`.description` gelesen, mit Rückfall auf
  die bisherigen generischen Selektoren, falls sich das Markup erneut
  ändert.
- **Filter nach Quelle, Typ und Status.** Die Liste lässt sich nach
  mydealz/spartanien, Erwachsene/Kinderdepot und Vorgeschlagen/Zu prüfen/
  Abgelehnt eingrenzen.
- **Ein Fund erscheint nur noch einmal**, auch wenn er für mehrere Inhaber
  infrage kommt - vorher gab es eine Karte je Person. Die Karte zeigt jetzt
  eine Checkbox je Name; ist der Fund für eine Person besser bewertet als
  für eine andere (z. B. echter Neukunde vs. bereits Kundin), zählt beim
  Einsortieren der bessere Fall, die abweichende Person zeigt ihren eigenen
  Status mit Begründung direkt daneben.
- **Übernehmen und Verwerfen wirken jetzt auf die ausgewählten Namen**, nicht
  mehr zwingend auf alle: ein Fund lässt sich für mehrere Personen auf einmal
  übernehmen (je ein Deal pro Auswahl), nicht ausgewählte bleiben offen
  stehen.

## 2.3.1

Fehlerbehebung, die im echten Betrieb aufgefallen ist: spartanien war beim
Live-Lauf nicht erreichbar, obwohl der Lauf als "erfolgreich" markiert
wurde - beides ist jetzt korrigiert.

- **spartanien-Abruf folgt jetzt Redirects.** `httpx` folgt
  Weiterleitungen standardmäßig nicht; die reale Seite leitet
  `/themen/bankprodukte/` auf `/themen` um, was bisher als Fehler
  ("spartanien nicht erreichbar") protokolliert wurde. Relative Links auf
  der Seite werden nach dem Redirect korrekt gegen die tatsächlich
  geladene Ziel-URL aufgelöst (nicht mehr gegen die ursprünglich
  konfigurierte). Betrifft auch den mydealz-Abruf, vorsorglich.
- **Status-Anzeige unterscheidet jetzt "erfolgreich" von "teilweise
  erfolgreich".** Bisher stand bei einem erfolgreichen Lauf mit einer
  fehlgeschlagenen Einzelquelle (z. B. nur spartanien nicht erreichbar,
  mydealz aber schon) trotzdem "✓ Letzter Lauf erfolgreich" direkt über der
  Fehlermeldung - das war widersprüchlich. Ein Lauf mit Fehlertext zeigt
  jetzt "⚠ Letzter Lauf teilweise erfolgreich"; komplett fehlgeschlagene
  Läufe (Rollback) weiterhin "✗ Letzter Lauf fehlgeschlagen".

## 2.3.0

Push-Benachrichtigung des KI-Deal-Finders ist jetzt konfigurierbar - keine
Schema-Migration nötig, nur zwei neue Add-on-Optionen.

- **`benachrichtigungen_aktiv`** (Standard: an) schaltet die Push-
  Benachrichtigung bei neuen Vorschlägen komplett ab, ohne den Lauf selbst
  oder den Vorschläge-Tab zu beeinflussen.
- **`notify_dienst`** (Standard: `notify`, also alle Geräte) adressiert
  gezielt ein einzelnes Smartphone statt aller Geräte/Personen - der Name
  ist der Home-Assistant-Dienst ohne `notify.`-Präfix, z. B.
  `mobile_app_pixel_8`.

## 2.2.0

Zwei Erweiterungen des KI-Deal-Finders (2.1.0): eine Status-Übersicht zum
letzten Lauf und eine deutliche Reduktion der Anthropic-API-Nutzung.
Enthält eine Schema-Migration (zwei neue Tabellen, eine neue Spalte) -
vorher wird automatisch eine Sicherheitskopie angelegt.

- **Status-Übersicht im Vorschläge-Tab.** Zeigt zum letzten Lauf: erfolgreich
  oder fehlgeschlagen, wie viele Funde je Quelle (mydealz/spartanien)
  geladen wurden, wie many davon neu sind, wie viele wegen Fehlern
  übersprungen wurden - inklusive Klartext-Fehlermeldung, falls welche
  auftraten (z. B. eine Quelle nicht erreichbar). `taeglicher_lauf()` wirft
  jetzt nie mehr nach außen: ein unerwarteter Fehler führt zu einem
  Rollback statt halb gespeicherter Vorschläge und wird als fehlgeschlagen
  protokolliert.
- **API-Nutzung deutlich reduziert.** Bevor ein Fund an Claude geschickt
  wird, prüft die App per Rohtext-Hash, ob dieselbe Quelle-URL mit
  demselben Text schon einmal geprüft wurde. Unveränderte Angebote lösen
  dann keinen erneuten API-Aufruf mehr aus; ein bereits als thematisch
  unpassend erkannter Fund wird dauerhaft übersprungen, ohne je wieder an
  die API zu gehen. Nur ein geänderter Rohtext (z. B. ein bearbeiteter
  Beitrag) löst eine erneute Prüfung aus. Die deterministische Bewertung
  (Mindestprämie, Sperrfrist, Bedingungen) läuft trotzdem bei jedem Lauf
  erneut, kostenlos und ohne API - eine inzwischen erreichte Sperrfrist
  wird dadurch weiterhin erkannt, auch wenn sich am Angebot selbst nichts
  geändert hat. Ein bereits vom Nutzer übernommener oder verworfener
  Vorschlag wird dabei nie überschrieben.
- Die Vorschläge-Übersicht zeigt zusätzlich, wie viele Funde je Lauf ganz
  ohne API-Aufruf erledigt wurden.

## 2.1.0

Erweiterung "KI-Deal-Finder" (eigenes Konzeptdokument, Ergänzung zum
Grundkonzept): ein täglicher Hintergrund-Lauf durchsucht mydealz und
spartanien nach neuen Neukunden-Prämien und schlägt echte Neuigkeiten im
neuen Tab **Vorschläge** vor. Enthält eine Schema-Migration (zwei neue
Tabellen) - vorher wird automatisch eine Sicherheitskopie angelegt.

- **Neuer Tab "Vorschläge".** Jeder gefundene, thematisch passende Fund wird
  angezeigt und nach Status gruppiert: vorgeschlagen (Kriterien eindeutig
  erfüllt), zu prüfen (unklar, z. B. keine erkennbare Sperrfrist) und
  automatisch abgelehnt (eingeklappt, mit Begründung, aber weiterhin
  sichtbar und trotzdem übernehmbar). Die KI *findet und extrahiert*, sie
  *entscheidet und speichert keine Fakten* - erst "Übernehmen" legt einen
  echten Deal an, über denselben Mechanismus wie der bestehende JSON-Import.
- **Mehrere Bedingungen pro Vorschlag**, nicht nur eine: Angebote bringen in
  der Regel mehrere unabhängig zu bewertende Bedingungen mit (Mindesteinlage,
  Gehaltseingang, Vertragslaufzeit, …) - analog zur bestehenden
  Bedingungen-Liste je Deal.
- **Push-Benachrichtigung** über die Home-Assistant-Core-API bei neuen
  vorgeschlagenen oder zu prüfenden Funden (nicht bei rein automatisch
  abgelehnten). Erfordert `homeassistant_api: true` im Add-on-Manifest
  (neu).
- **Neue Add-on-Optionen**: `anthropic_api_key`, `anthropic_model`,
  `mindestpraemie`, `mydealz_gruppe`, `spartanien_url` - alle optional, ohne
  API-Key bleibt der KI-Deal-Finder einfach inaktiv.
- Die Suche gilt für alle Inhaber, auch minderjährige.
- Ändert sich ein Angebot (z. B. eine höhere Prämie), entsteht ein neuer
  Vorschlag statt eines stillen Updates - die Historie bleibt
  nachvollziehbar. Ein inhaltlich unveränderter Fund wird nicht erneut
  vorgeschlagen.
- Ein Fund von mydealz wird beim Übernehmen als Prämien-Quelle "Bank"
  angelegt (das Kernmodell kennt nur "Spartanien" und "Bank"); die
  tatsächliche Herkunft bleibt über die mitgegebene URL nachvollziehbar.

## 2.0.0

Sammelkorrektur aus dem Fachlichkeits-Review (Teil 3 von 3): die fachliche
Logik. Enthält eine Schema-Migration - vorher wird automatisch eine
Sicherheitskopie angelegt.

- **Neue Kategorie "Zu prüfen" unter Zu erledigen.** Sammelt lose Fäden, die
  keine Stufe im Ablauf sind: Bedingungen oder Prämien, die nach der
  Kündigung noch offen stehen; Deals ohne erfasste Prämie; gekündigte Deals
  ohne auswertbaren Kündigungsmonat. Abgehakte Hinweise verschwinden, kommen
  aber zurück, wenn sich die Fakten dahinter ändern - etwa wenn eine weitere
  unbezahlte Prämie hinzukommt. Ein neu angelegter Deal wird 72 Stunden
  geschont, damit er nicht sofort wegen fehlender Prämien auftaucht.
- **Ein gekündigter und bestätigter Deal gilt als abgeschlossen.** Bisher
  hielt eine einzige nie abgehakte Bedingung ihn in "Bedingungen" - er stand
  gleichzeitig in der ToDo-Liste und in den Sperrfristen. Die offene
  Bedingung wird dabei *nicht* stillschweigend abgehakt, sie erscheint unter
  "Zu prüfen".
- **Überfällige Prämien werden markiert.** Bisher war "erwartete Auszahlung"
  nur eine Notiz. Jetzt fällt auf, wenn eine Prämie nicht gekommen ist: einen
  Monat nach dem erwarteten Monat, oder - wenn kein Monat hinterlegt ist -
  zwei Monate nach der zuletzt erfüllten Bedingung.
- **Stornieren nutzt ein eigenes Feld.** Bisher wurde ein stornierter Deal als
  "gekündigt" markiert und tauchte dadurch dauerhaft in den Sperrfristen auf,
  obwohl er nie zustande gekommen ist. Prämien werden weiterhin auf 0 gesetzt
  und Bedingungen abgehakt - ein stornierter Deal ist erledigt.
- **Freibetrag mit Jahresangabe.** Der Sparer-Pauschbetrag gilt pro
  Kalenderjahr; eine jahresübergreifende Summe beantwortete keine sinnvolle
  Frage. Die Übersicht zeigt jetzt laufendes Jahr und Vorjahr getrennt.
  Bestehende Freibeträge werden dem Jahr 2026 zugerechnet - die
  Vorjahresspalte ist deshalb zunächst leer.
- **Abhaken ist wiederholungssicher.** Die Häkchen in "Zu erledigen"
  schalteten den Wert bisher um, statt ihn zu setzen. Eine doppelt
  ankommende Anfrage machte damit die Aktion wieder zunichte. Besonders
  unangenehm beim Kündigen: ein gepflegter Kündigungsmonat wurde durch den
  heutigen ersetzt und verfälschte die Sperrfristen. Ein bereits gesetzter
  Monat bleibt jetzt stehen; beim Zurücknehmen wird er geleert.
- **Zugangsdaten-Hinweis endet mit der Kündigung.** Für ein gekündigtes Konto
  ist er gegenstandslos, blieb aber dauerhaft in der Liste stehen.
- **Hinweis auf denselben Deal.** Legt man eine Kombination aus Bank,
  Kontoart und Inhaber erneut an, weist die App auf den früheren Deal hin -
  mit Unterscheidung, ob dessen Sperrfrist schon abgelaufen ist. Bewusst nur
  ein Hinweis: nach Ablauf der Sperrfrist ist die zweite Runde der Normalfall.
- **Kündigungs-Anweisungen kommen beim Anlegen.** Bisher wurden sie erst beim
  nächsten Neustart des Add-ons eingesetzt - also gerade dann nicht, wenn man
  sie braucht. Und ein bewusst geleertes Feld füllte sich beim Start wieder
  von selbst. Jetzt wird der Vorschlag einmalig beim Anlegen gesetzt, danach
  bleibt das Feld unangetastet.
- Der Sperrfristen-Tab führt keine zweite Liste mehr für Deals ohne
  Kündigungsmonat; die stehen jetzt unter "Zu prüfen".

## 1.9.0

Sammelkorrektur aus dem Fachlichkeits-Review (Teil 2 von 3): Datenqualität
und Zeitangaben. Enthält eine Datenmigration - vorher wird automatisch eine
Sicherheitskopie angelegt.

- **Prämien-Quelle wird geprüft.** Bisher wurde jeder Wert gespeichert, auch
  "Bank" oder "Spartanien" mit großem Anfangsbuchstaben. Das Auswahlfeld im
  Formular kennt solche Werte nicht - beim nächsten Speichern wurde daraus
  stillschweigend "Spartanien", eine Bank-Prämie wechselte also unbemerkt die
  Quelle. Schreibweise und Leerzeichen werden jetzt verziehen, unbekannte
  Quellen abgelehnt. Vorhandene Einträge werden einmalig bereinigt.
- **Ein Monatsformat für beides.** "Gekündigt im Monat" verwendet jetzt
  dasselbe Format wie "Erwartete Auszahlung": `JJJJ-MM`, also z. B. `2026-07`.
  Bestehende Werte werden automatisch umgestellt. Beide Felder werden beim
  Speichern geprüft, statt eine falsch formatierte Eingabe später als
  "fehlt" zu behandeln. Alte Angaben im Format `MM.JJ` bleiben lesbar.
- **Uhrzeiten in Ortszeit.** Zeitstempel im Protokoll und im Excel-Export
  wurden in UTC angezeigt, im Sommer also zwei Stunden zu früh. Gespeichert
  bleibt UTC (eindeutig und ohne Migration), angezeigt wird Ortszeit. Beim
  Start steht die erkannte Zeitzone im Add-on-Protokoll.
- **"Kündbar ab" wird nicht mehr als fehlend angemahnt.** Ein leeres Feld
  bedeutet "keine Sperrfrist" und ist damit eine Angabe, keine Lücke. Der
  Anteil gepflegter Deals in der Vollständigkeit steigt dadurch.
- **Sicherheitskopie nur noch vor echten Migrationen.** Bisher wurde bei
  jedem Start kopiert, immer über dieselbe Datei. Ein einziger Neustart nach
  einem versehentlichen Löschen genügte, und die Kopie enthielt den kaputten
  Stand. Jetzt wird nur kopiert, wenn wirklich eine Migration ansteht, und
  der Dateiname nennt die Ziel-Version (`praemien.db.vor-0005.bak`).

## 1.8.0

Sammelkorrektur aus dem Fachlichkeits-Review (Teil 1 von 3): ausschließlich
Anzeige- und Robustheitsfehler, das fachliche Verhalten bleibt unverändert.
Keine Datenbank-Migration nötig.

- Fix: Der erste Balken der Pipeline ("Bedingungen") blieb ungefärbt - die
  CSS-Klasse hieß anders als der Status.
- Fix: Der Fortschrittsbalken in der Deal-Liste hatte nur fünf Segmente bei
  sechs Status; abgeschlossene Deals zeigten deshalb keine aktuelle Position.
- Fix: Das "+" in der Vollständigkeit sprang bei "Erwartete Auszahlung" ins
  Leere, weil das Eingabefeld keine ID trug.
- Fix: Die Vollständigkeit zeigte die Prämien-Quelle klein ("spartanien")
  statt wie überall sonst großgeschrieben.
- Fix: Ein Filter mit unsinnigem Wert (z. B. `?inhaber_id=abc`) führte zu
  einem Serverfehler statt ihn zu übergehen. Gleiches gilt jetzt für die
  Seitenangabe im Protokoll.
- Fix: Eine unbekannte Deal-ID (alter Link, zweiter Tab) zeigt eine
  Fehlerseite mit Hinweis statt eines Serverfehlers.
- Fix: Eine Eingabe aus reinen Leerzeichen legte einen Deal mit leerer Bank
  an - das Formular meldet nun, welches Feld fehlt.
- Fix: Doppelt vergebene HTML-ID im Deal-Formular entfernt.
- Fix: Die Navigation markierte hinter Ingress keinen Reiter; Unterseiten wie
  ein geöffneter Deal gehören jetzt sichtbar zum Reiter "Deals".
- JSON-Anlage: Es lässt sich jetzt auch eine **Liste** mehrerer Deals in
  einem Durchgang einfügen. Fehler werden als lesbare Liste in Deutsch
  gemeldet ("Deal 2: kontoart fehlt") statt als technischer Rohtext.
- JSON-Anlage ist ein echter Auf-/Zuschalter statt zweier Schaltflächen, die
  nur wie einer aussahen.
- Import: Randleerzeichen werden entfernt - bisher entstanden über den
  Import Kontoarten wie " Depot", die der Formularweg so nicht erzeugt hat.
- Import: Die "nicht nötig"-Häkchen aus der Vollständigkeit lassen sich
  mitgeben (`uebersprungene_felder`).
- Protokoll: Seitenweise Anzeige (200 Einträge je Seite) statt einer einzigen
  sehr langen Tabelle; ältere Einträge sind jetzt überhaupt erreichbar.
- Datenbank: Fremdschlüssel werden jetzt durchgesetzt, damit keine Prämien
  oder Bedingungen ohne zugehörigen Deal entstehen können.
- Tabellenzeilen sind per Tastatur erreichbar, Listen-Markup korrigiert.
- Intern: erste Testabdeckung für die abgeleiteten Sichten (34 Tests),
  veraltete FastAPI-Startschnittstelle ersetzt.
## 1.7.3

- Caching: zusätzlich zu Cache-Control werden jetzt auch die Legacy-Header
  Pragma und Expires gesetzt (für alle Seiten und statischen Dateien).
  Ältere Android-Webviews werten Cache-Control teilweise nicht aus und
  zeigten nach einem Update weiterhin die alte Oberfläche.

## 1.7.2

- Deals-Filter: Checkboxen im Inhaber-/Status-Dropdown im App-Design
  (abgerundet, mit Häkchen) statt native OS-Checkbox - konsistent zum
  restlichen Look, unabhängig vom Browser.

## 1.7.1

- Deals-Filter: das native Mehrfachauswahl-Feld (große, unformatierte
  Liste) durch ein kompaktes Dropdown mit Checkboxen ersetzt - passt
  wieder zum Design der App.

## 1.7.0

- Fix: Filtern im Deals-Tab führte zu einem Fehler, wenn "Alle Inhaber"
  ausgewählt war (leerer Wert konnte nicht als Zahl geparst werden).
- Deals-Filter: Inhaber und Status lassen sich jetzt per Mehrfachauswahl
  (Strg/Cmd-Klick) filtern statt nur einzeln. Neuer "Zurücksetzen"-Link,
  wenn ein Filter aktiv ist.

## 1.6.4

- Protokoll: Button "Protokoll leeren" (samt Route) wieder entfernt.

## 1.6.3

- Protokoll: neuer Button "Protokoll leeren", um alle bisherigen Einträge
  unwiderruflich zu löschen.

## 1.6.2

- Protokoll: neue Spalten Person, Bank und Kontoart pro Eintrag (auch nach
  dem Löschen eines Deals noch lesbar, da zum Zeitpunkt des Eintrags
  gespeichert statt live nachgeschlagen).
- Protokoll: neue Spalte "JSON" mit dem kompletten Stand der jeweiligen
  Zeile zu diesem Zeitpunkt - zusätzlich zu den Vorher-/Nachher-Werten je
  Feld, auch bei "geändert"-Einträgen (vorher nur bei neu/gelöscht).

## 1.6.1

- "Zu erledigen": Prämien-Quelle wird jetzt großgeschrieben angezeigt
  ("Spartanien" / "Bank" statt "spartanien" / "bank").

## 1.6.0

- Neuer Tab "Protokoll": erfasst automatisch jede Änderung an Deals,
  Prämien, Bedingungen, Aufgaben, Links, Banken und Inhabern - mit
  Vorher-/Nachher-Wert je Feld und Zeitstempel. Bei neu angelegten oder
  gelöschten Deals wird zusätzlich das komplette JSON protokolliert.
  Läuft vollautomatisch über die Datenbank-Ebene, keine Route muss dafür
  extra angepasst werden.

## 1.5.2

- Fix: Alle Seiten werden jetzt mit "Cache-Control: no-store" ausgeliefert,
  damit insbesondere die Home-Assistant-Companion-App die Seiten nicht
  mehr als Ganzes zwischenspeichert. Vorher blieb nach einem Add-on-Update
  dort teilweise noch die alte, unformatierte Seite sichtbar, obwohl der
  Server schon die neue Version auslieferte.

## 1.5.1

- Fix: CSS-Datei wird jetzt mit einer Versions-Kennung geladen, damit der
  Browser nach einem Update nicht mehr eine veraltete, gecachte Version
  anzeigt (das ließ z.B. den Sperrfristen-Tab unformatiert aussehen).
- "Pro Inhaber" in der Übersicht is jetzt eine echte Tabelle mit den
  Spalten Person, Erhalten, Offen und Freibetrag.

## 1.5.0

- Neuer Tab "Sperrfristen": zeigt für alle gekündigten Deals die Monate
  seit Kündigung je Bank, Kontoart und Inhaber - rot bei unter 6 Monaten,
  orange bis 12 Monaten, grün darüber. Älteste Kündigung steht oben.
- Übersicht zeigt jetzt pro Inhaber zusätzlich den genutzten Freibetrag.

## 1.4.0

- ToDos lassen sich jetzt direkt in "Zu erledigen" abhaken (Bedingung
  erfüllt, Prämie erhalten, gekündigt, Kündigung bestätigt, Zugangsdaten
  gesichert, Aufgabe erledigt) - kein Umweg mehr über die Deal-Seite nötig.
- Bedingungen und Prämien werden pro Deal zu einer Zeile zusammengefasst;
  bei mehreren offenen Posten öffnet ein Klick einen Dialog zum einzelnen
  Abhaken.
- Beim Abhaken von "Kündigen" wird automatisch der aktuelle Monat als
  Kündigungsdatum gesetzt.

## 1.3.0

- Neuer Pipeline-Status "Auf Kündigung warten": greift, wenn alles erledigt
  ist, aber "Kündbar ab" noch in der Zukunft liegt.
- Deals lassen sich jetzt stornieren (auf Abgeschlossen setzen) - offene
  Bedingungen gelten dann als erfüllt, noch nicht erhaltene Prämien werden
  auf 0 gesetzt.
- "Zu erledigen" zeigt die ToDo-Kategorien jetzt als Tabs statt
  untereinander.

## 1.2.0

- Automatischer Vorschlag für "Kündigung Anweisungen" bei jedem Start:
  recherchierte Kündigungswege für 10 Banken/Kontoarten (Bfor, Ferratum,
  Quirion, Traders Place, BBBank, DB Max blue, Comdirect, 1822direkt,
  C24 Bank, S Broker) werden auf noch nicht gekündigte Deals ohne eigene
  Anweisung angewendet - bereits gesetzte oder vom Nutzer bearbeitete
  Werte werden nie überschrieben (`kuendigung_hinweise.py`).

## 1.1.1

- Fix: `/deals/{id}/kuendigung-hinweis` akzeptiert jetzt auch JSON-Bodies
  (zusätzlich zu normalen Formulardaten).

## 1.1.0

- Neues Feld "Kündigung Anweisungen" je Deal (Freitext + optionaler Link,
  z. B. zu einem PDF-Kündigungsformular).
- Excel-Export aller Deals (Deals → Export) with Sheets für Deals, Prämien,
  Bedingungen, Aufgaben und Links.

## 1.0.2

- Redesign gemäß GUI-Mockups: Design-System (Farben, Space Grotesk / Inter /
  IBM Plex Mono), Hero-Kennzahlenkarte, segmentierte Pipeline, Status-Chips,
  Toggle-Switches, Vollständigkeits-Chips, Desktop-Tabellenansicht.

## 1.0.1

- Add-on-Konfigurationsordner (`addon_config`) statt `/data` für
  `seed-data.json` - macht den Ordner per Samba/Datei-Explorer sichtbar.

## 1.0.0

- Erste Version: Übersicht, Deal-Verwaltung (Formular & JSON-Import),
  abgeleitete ToDo-Liste, Vollständigkeits-Übersicht, Alembic-Migrationen.
