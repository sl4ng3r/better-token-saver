# Abnahme von BTS

Stand: 28. November 2026. Lokale Entwicklung auf macOS mit Python 3.14.4, Git 2.53.0 und Codex CLI 0.171.0-alpha.13.2. Der optionale Compose-Test verwendet Python 3.11 auf Linux.

## Praktischer Vollständigkeitstest der Nutzerübersicht 0.1.20 (17. Dezember)

Ein neuer frischer nativer Sol-6.1-Planer mit High wurde ausschließlich zur Planung eines isolierten Bibliotheks-Testauftrags gestartet. Drei tatsächliche Host-Turns belegen Originalanalyse mit sechs Rückfragegruppen, erste ausdrücklich synthetische Kundenantwort und spätere Ergänzung/Änderung. Die zweite Antwort ersetzte Menge 1–1000 durch 0–9999 sowie das Verbot leerer Kennungen durch deren Zulässigkeit; außerdem wurden keine Aggregation/Summenzeile/Sortierung, Rohdatenformeln ohne Spreadsheet-Sicherheitszusage und späterer PDF-/Downloadwunsch festgelegt. Es wurden keine neuen Produktentscheidungen des Nutzers vorgetäuscht und keine echten Fachdialoge mit ihm simuliert.

Der Koordinator hatte vor dem endgültigen Modelltext unabhängig 38 fachliche Punkte aus Originalauftrag und beiden Antwortdateien erfasst. Der manuelle semantische Abgleich fand 38/38 im tatsächlich ausgeschriebenen Nutzerplan, zwei korrekt ersetzte Altregeln, keine nur im technischen Plan versteckten Punkte und keine unbestellten fachlichen Ergänzungen. Die Zuordnung belegt jeden Punkt wörtlich in seinem Paketabschnitt; 14 Paketpunkte und drei gemeinsame Rahmenpunkte bündeln die einzelnen Regeln. Fünf ausführbare Negativkontrollen weisen fehlende Punkte, erfundene Zitate, veraltete Regeln, Detailplan-only-Belege und den alten Runde-1-Entwurf ab. Diese Belegkontrollen sind kein automatischer semantischer Vollständigkeitsbeweis.

Das vollständige Manifest wurde mit dem installierten Helfer validiert und zusammen mit dem technischen Plan gespeichert; Planhash `6681c8e93b6398ea9c1be3e79507932797d2da22562590408e996b3dd44453e6`. Das Fixture blieb sauber, HEAD/Index unverändert, ohne Lauf oder neue Worktrees. Es wurde kein Umsetzungs-/Reviewagent gestartet, keine Freigabe erfragt, keine Anwendung geändert und kein Containerlauf durchgeführt. Vorhandene BTS-Quelldateien, HEAD und Index wurden vor dieser separaten Dokumentation als unverändert geprüft. Kein Releasewechsel oder Installationsupdate erforderlich.

Lokale Nachweise liegen unter `dist/user-plan-check-0.1.20-2026-12-17/`: `report.md`, vollständiger Nutzer- und Detailplan, Originalauftrag, tatsächliche Rückfragen, beide synthetischen Antworten, unabhängige Quellen-/Zitatzuordnung, Modellmetadaten und Grenzprüfungen. `python3 check_coverage.py .` reproduziert dort die Belegkontrollen. Der vollständige tatsächlich generierte Nutzerplan wird im Hauptchat ausgegeben. Ein kontrollierter Test garantiert keine Vollständigkeit für beliebige spätere Aufgaben; native Dialogoberfläche, Umsetzung und deren Fehlerquote waren ausdrücklich nicht Gegenstand dieses Tests.

## Fachlich vollständiger Nutzerplan 0.1.20 (17. Dezember)

Nutzerfeedback zum Praxistest: Die Chatübersicht war zu kurz; alle in Auftrag und Planungsfragen vereinbarten fachlichen Punkte sollen sichtbar nach Paketen gruppiert sein. Die bisherige Vorgabe „one short entry per package“ wurde daher ersetzt. Skill, Planer- und Koordinatorvertrag fordern einen verständlichen, fachlich vollständigen Nutzerplan ohne feste Satz-/Punktbegrenzung. Regeln, konkrete Werte/Grenzen, Rand-/Fehlerfälle, Datenverhalten und Ausnahmen dürfen nicht nur im verlinkten technischen Detailplan stehen. Die Planung ordnet jeden fachlichen Punkt über Quelle/Entscheidung → Paket → tatsächliche Chat-Aussage → Detailabnahme/Test zu; fehlende oder widersprüchliche Punkte blockieren die Freigabevorlage. Spätere Änderungen müssen beide Planebenen samt Zuordnung aktualisieren. Der vollständige technische Agentenauftrag bleibt erhalten.

`examples/user-plan.example.md` zeigt dieselbe Darstellungsform am Bestell-CSV-Test mit ausführlicheren fachlichen Punkten pro Paket. Es ist ein Illustrationsbeispiel, keine neue Freigabe oder Änderung des bereits abgeschlossenen Testlaufs. Der Detailplan-Link benennt ausdrücklich `plan.md`.

Der neue Paket-/Vertragstest schlug vor der Anpassung wegen fehlender Vollständigkeitsregeln fehl und bestand danach. Alle 79 Tests bestanden lokal und im neu gebauten Python-3.11-Compose-Container. Compose-Konfiguration, CLI-Hilfe, Smoke-Fixture, Paketbuild und Diff-Formatprüfung bestanden. Die neue semantische Vollständigkeitsregel wurde nicht erneut mit einem nativen Planungsagenten praktisch getestet; Text-/Paketprüfungen garantieren keine tatsächliche Modellentscheidung. Keine neue Laufzeitlogik, Datenhaltung oder Serviceinstallation; der frühere Praxistest bleibt ein Nachweis für 0.1.19 mit der dort gezeigten kurzen Übersicht.

## Praktischer nativer Planungstest 0.1.19 (17. Dezember)

Der isolierte Bibliotheks-Testlauf `1d86f50c7cd7480d` hat tatsächlich `completed` erreicht. Ein frischer Sol-6.1-Planer erstellte nach Quelluntersuchung zwei abhängige Pakete für Dezimalpreise und CSV-Ausgabe, Szenarien-/Testzuordnung und einen gesonderten Vollständigkeitscheck. Der Hauptchat zeigte eine verständliche Paketübersicht und verlinkte den vor Freigabe gespeicherten vollständigen technischen Detailplan (44.711 Bytes, elf echte Quellreferenzen). Der Nutzer gab genau diesen Plan ausdrücklich über den nativen Dialog frei und bestätigte später, dass der vollständige Plan rechts in Codex geöffnet ist. Chatübersicht, technischer Detailplan und maschinenlesbares Manifest sind damit getrennt praktisch verwendet worden.

Zwei frische Luna-6-Agenten setzten die Pakete testgetrieben um. Host-`session_meta`/`turn_context`-Nachweise bestätigen die tatsächlichen Modelle samt High für Sol, beide Luna-Agenten sowie drei getrennte Terra-6.1-Reviewer. Zwei Paketreviews und ein frisches Gesamtreview bestanden ohne bestätigte Befunde. Die Integration bestand alle zehn assertgebundenen Pflichtszenarien und zwölf Tests; der tatsächlich gebaute Python-3.11-Compose-Container bestand ebenfalls zwölf Tests und wurde entfernt. Ein unabhängiges ganzzahliges Geld-Orakel und CSV-Prüfungen bestanden 297 Assertions einschließlich 250 deterministischer Preisfälle, sowohl vor als auch nach der lokalen Übernahme. Im ursprünglichen Fixture sind genau die vier geplanten Dateien geändert; HEAD/Index blieben unverändert. BTS-Laufzeit, Skills und Version wurden durch diese Abnahme nicht verändert.

Beobachtete Reibung: Der erste P1-RED-Nachweis wurde wegen zusammenlaufender unittest-stdout/stderr-Marker abgelehnt. Luna korrigierte die Zeilentrennung in der Testausgabe und wiederholte gültiges RED vor Produktionsänderungen. Der Planer bestätigte dies als technische Ausführungshilfe zum bestehenden Plain-Line-Vertrag; P2 erhielt den Hinweis und hatte direkt gültige Marker. Die Worktree-Integration erforderte reguläre Host-Dateisystemberechtigung. Der erste Linktitel ließ den Dateityp offen; nach erneuter Kennzeichnung als `plan.md` bestätigte der Nutzer die Öffnung. Keine fachliche oder Codekorrektur nach einem Review nötig.

Dauerhaft lokal gesicherte Nachweise: `dist/native-plan-check-0.1.19-2026-12-17/report.md`, vollständiger Plan/Manifest, Modellmetadaten, Freigabe-/Laufnachweise, RED/GREEN-Artefakte, Reviewresultate, Compose-Protokoll, unabhängiges Orakel und Ergebniscode. Der freigegebene Planhash ist `7e1d79620572704fc83c67ebd62c3e55c0c371c6e0cde281a4ccfe1546bf1910`; der übernommene Ergebnisdigest `2ece64365e0e6460c5aba23406f2d2905e115440a8541eecbbc869dc719c6524`. Originales Testrepository und alle sechs Worktrees bleiben erhalten.

Grenzen: ein vollständig spezifizierter kleiner Zweipaket-Test, kein Nachweis genereller Fehlerfreiheit, geringerer Fehlerquote gegenüber normalem Planmodus oder Tokenersparnis. Fachliche Rückfragerunden, native Planmodus-Schreibverbote und tatsächliche Kompaktierung/Wiederaufnahme wurden nicht mitgetestet. Sichtbare Öffnung ist durch Nutzerrückmeldung bestätigt, nicht durch automatische Pixelprüfung. Die nachstehende ursprüngliche 0.1.19-Abnahme beschreibt den früheren Stand vor diesem Praxistest.

## Vertiefte Planung und verlinkter Agentenplan 0.1.19 (17. Dezember)

`$bts-plan` trennt die verständliche Paketübersicht im Chat vom vollständigen technischen Agentenauftrag. `references/planning-quality.md` fordert Auswirkungs-/Randfallanalyse, Einordnung angrenzender Themen, Auflösung wesentlicher fachlicher Entscheidungen, konkrete Schnittstellen/Algorithmen/Fehlerregeln und Testvorgaben je Paket sowie einen gesonderten Vollständigkeitscheck aus Sicht eines schwächeren Umsetzungsmodells. Planungsnotizen ordnen Anforderungen/Szenarien konkreten Paketen und Testassertionen zu. Der Detailplan wird auf fehlerarme Ausführung optimiert; technische Informationen dürfen nicht für menschliche Lesbarkeit entfallen.

Der neue Helferbefehl `plan save --file JSON --notes-file MD` validiert aktuelle Referenzen und speichert vor Umsetzungsfreigabe neue `.bts/plans/<id>/plan.md` und `plan.json`, ohne Laufstart oder Git-Änderungen. Markdown enthält alle Manifestfelder verlustfrei plus Planungsnotizen. Neue Fassungen erhalten neue Pfade; der Koordinator verlinkt den verifizierten Detailplan, behält Pfade/Hashes in Chat/Übergaben und nutzt nach Freigabe den identischen erneut geprüften Manifeststand. Native Planmodus-Schreibverbote gelten weiterhin; nicht erlaubte Ablage wird als konkrete Blockade gemeldet.

Zehn neue automatisierte Prüfungen reproduzierten zunächst die fehlende Ablage/CLI und reservierten Pfade. Sie decken aktuelle/ungültige Referenzen, vollständige technische Inhalte, JSON/Markdown-Hashes, neue Versionen mit Erhalt älterer Pläne, Git-HEAD/Index/Vorarbeiten, Snapshot-Ausschluss, Symlinks/tracked Dateien, bestehende Ignore-Regeln, Teil-Schreibfehler und die getrennte Ausführungsfreigabe samt anschließendem Laufstart aus dem gespeicherten Manifest ab. Alle 78 Tests bestanden lokal und im neu gebauten Python-3.11-Compose-Container. Die abschließend erweiterten Inhalts-/Freigabeassertionen bestanden zusätzlich gezielt lokal und im erneut gebauten Container. Die Paket-Linkprüfung fand zuvor einen beispielhaften statt realen Dateilink in der neuen Dokumentation; er wurde entfernt, die Paketprüfung ist grün.

Compose-Konfiguration, CLI-Hilfe, Smoke-Fixture, Paketbuild und Diff-Formatprüfung bestanden. Die neue Planungstiefe und der semantische Vollständigkeitscheck sind Agentenverträge, keine maschinell garantierte Entscheidungsqualität. Eine tatsächliche mehrstufige Planung mit kleineren Umsetzungsmodellen und ein Vergleich zum normalen Planmodus stehen noch aus; geringere Fehlerquote oder Tokenersparnis werden nicht behauptet. BTS bleibt ein lokales Plugin ohne Serverdienst, Datenbank oder Cockpit-Installation.

## Gründlicher Anwendungsreview 0.1.18 (17. Dezember)

Umfassende Prüfaufträge werden nach ihrer Bedeutung erkannt, unabhängig vom genauen Wortlaut. Der Skill übergibt dem einen konfigurierten Reviewer den neuen Vertrag `references/application-review.md`. Er fordert eine Komponenten-/Funktionsübersicht, schichtübergreifende Nutzerabläufe, gezielte Fehler-/Sicherheitsfälle, Datenhaltung, Integrationen und Deployment-Prüfung. Ein erneuter Komplettreview untersucht den aktuellen Anwendungsstand unabhängig von früheren Befunden und dem letzten Diff. Eng begrenzte Prüfaufträge bleiben begrenzt. Der Abschlussbericht weist geprüfte Bereiche, statische und ausgeführte Nachweise sowie Lücken aus; fehlende Bereiche gehen an denselben Reviewer zurück oder führen zu einem ausdrücklich teilweisen Bericht. Die Grenze gegen automatische Reviews nach späteren Fixaufträgen bleibt bestehen.

Zwei neue Paket-/Vertragsregressionen schlugen vor Ergänzung wegen des fehlenden Prüfvertrags und Dispatch-Verweises fehl. Danach bestanden alle 68 Tests lokal und im neu gebauten Python-3.11-Compose-Container. Die Tests sichern Auslieferung, semantische Scope-Anweisungen, Pflichtprüfschritte, Abschluss- und Schreibgrenzen ab; sie simulieren keine Modellentscheidungen. Compose-Konfiguration, CLI-Hilfe, Smoke-Fixture, Paketbuild und Diff-Formatprüfung bestanden. Der Testcontainer wurde mit `--rm` entfernt. Die lokale Entwicklungsinstallation wurde auf 0.1.18 aktualisiert. BTS bleibt ein lokales Plugin ohne Serverdienst, Datenbank oder Cockpit-Installation.

Tatsächliche Gründlichkeit und Erkennung unterschiedlicher Formulierungen im Desktop-Chat sind weiterhin praktisch zu bestätigen; die Textregressionen sind kein Nachweis vollständiger Fehlererkennung.

## Eigenständiges Review ohne automatische Folgerunde 0.1.17 (15. Dezember)

Nutzerbefund: Nach einem einzelnen `$bts-review` und einem anschließenden Fixauftrag startete der Hauptchat erneut ein Review. Die bestehenden Anweisungen trennten das Einzelreview vom Paketlauf, regelten die spätere Korrektur aber nicht ausdrücklich. Skill und Koordinatorvertrag beenden das Einzelreview jetzt mit dem Bericht. Ein Fixauftrag erlaubt normale Umsetzung und Tests; ein weiteres BTS-Review benötigt einen ausdrücklichen Prüfauftrag. Automatische Korrekturreviews im freigegebenen `$bts-plan`-Lauf samt passendem Resume bleiben verpflichtend. Die Grenze ist auch in Zusammenfassungen zu erhalten.

Zwei neue Vertragsregressionen schlugen vor der Ergänzung wegen der fehlenden Regeln fehl und bestanden danach. Sie prüfen die ausgelieferten Skill-/Koordinatoranweisungen im gebauten Archiv und den Erhalt der Pflichtreviews im Gesamtablauf. Alle 66 Tests bestanden auf macOS und im neu gebauten Python-3.11-Compose-Testcontainer. Compose-Konfiguration, CLI-Hilfe, Smoke-Fixture und Diff-Formatprüfung bestanden; nach `--rm` blieb kein Testcontainer zurück. BTS bleibt ein lokales Plugin ohne Serverdienst, Datenbank oder Cockpit-Installation.

Die lokale Entwicklungsinstallation wurde über den appgebündelten Helfer auf 0.1.17 aktualisiert. Die Vertragsregressionen prüfen Anweisungstexte, keine tatsächliche mehrstufige Desktop-Unterhaltung. Das Verhalten nach Review → Fixauftrag muss in einem neuen Chat mit der aktualisierten Installation noch praktisch bestätigt werden.

## Einmalige Anschlussfrage und Chat-Ruhemodus 0.1.9

Der freigegebene Ablauf ergänzt einen ausschließlich im Gesprächskontext geführten Zustand: `inactive`, `active`, `armed`, `pending`, `dormant`. Nach erfolgreichem `completed` des im selben Chat bearbeiteten Laufs löst erst ein neuer Arbeitsauftrag eine einmalige Ja/Nein-Rückfrage aus. Nein ist vorausgewählt; tatsächliche Antworten sind erforderlich. Ja startet neue Planung mit erneuter Umsetzungsfreigabe. Nein bearbeitet den gemerkten Auftrag normal und unterdrückt weitere Angebote bis zum nächsten ausdrücklichen BTS-Plan-Aufruf. Configure/Status reaktivieren nicht, andere Chats und gespeicherte Modelle bleiben unabhängig. Es gibt keine neuen CLI-Befehle, Laufdatenformate, Hooks oder globalen Deaktivierungen.

14 gezielte Paket-/CLI-/Aktivierungsprüfungen bestanden im neu gebauten Compose-Testcontainer (Python 3.11). Alle vier Skills bestanden den offiziellen Strukturvalidator; Compose-Konfiguration, Paketbuild und Diff-Formatprüfung ebenfalls erfolgreich.

Eine frische native Testinstanz bearbeitete elf aufeinanderfolgende Turns mit insgesamt 15 Entscheidungen: Danke/Erklärungsfrage, neuer Auftrag, Ergänzung bei offener Frage, Nein, weiterer Auftrag, Configure/Status, ausdrücklicher Plan-Neustart, neuer Abschluss und erneutes Angebot, Ja sowie unabhängige Fälle für neuen Chat, übergebene Zusammenfassung, Pause und Abbruch. Die Zustandsfolge, Nein-Vorauswahl, Auftragsübernahme und Trennung von Planung/Umsetzungsfreigabe entsprachen dem Plan. Strukturierte tatsächliche Antworten wurden ausgewertet und lokal ignoriert unter `dist/postrun-lifecycle-check-0.1.9.json` gesichert.

Die Verhaltensprobe nutzte ein echtes natives Modell über mehrere Turns, aber synthetische Laufnachweise und simulierte Dialogantworten. Sie änderte keine echten Projekte, startete keine Umsetzung und zeigte keine echten Dialoge. Sichtbares Desktop-Dialogverhalten, Persistenz einer offenen UI-Frage und tatsächliche Kontextkompaktierung sind weiterhin nicht praktisch abgenommen; ein im Test übergebener Zusammenfassungsmarker ist kein Beweis für automatische Zustandserhaltung durch den Host.

## Begrenzung der Umsetzungsrolle 0.1.8 (11. Dezember)

Der Nutzer vermutet, dass das konfigurierte kleinere Umsetzungsmodell teils bei gewöhnlichen Aufgaben startet; dafür liegt noch kein konkreter Ablaufnachweis vor. Die neue Regel reserviert BTS-Umsetzungsagenten für konkrete Arbeitspakete eines vollständigen freigegebenen Plans. Vor jedem Dispatch sind Originalrepo, freigegebener Lauf, Paket-ID, Status und Paketkontext zu prüfen. Dies umfasst frühes Integrationssetup, Ersatzagenten und Korrekturen. Configure und Status bleiben ohne Agentenstart; allgemeine Aufgaben und Planerstellung verwenden die BTS-Umsetzungsrolle nicht. Resume benötigt einen passenden vorhandenen freigegebenen Paketplan.

Die Python-Laufzeit prüft bereits explizite Freigabe, gültige nichtleere Paketpläne und Paketzuordnung. Die Anpassung verschärft die Skill-/Agentenaufträge vor dem nativen Spawn; sie ist keine neue globale Sperre für beliebige Host-Agenten. Reales Desktop-Verhalten nach normalen Folgeaufträgen muss noch praktisch geprüft werden.

60 Tests bestanden im neu gebauten Compose-Testcontainer (Python 3.11), einschließlich zwei neuer Regressionstests: Modellkonfiguration ohne gültigen freigegebenen Paketplan erzeugt keinen Lauf; fehlender Lauf oder unbekannte Paketzuordnung registriert keinen Worker. Die zwei Tests bestanden zusätzlich auf macOS. Alle vier Skills bestanden den offiziellen Strukturvalidator; Compose-Konfiguration, Paketbuild und Diff-Formatprüfung ebenfalls erfolgreich. Diese Nachweise prüfen Helfer und Paket, nicht die tatsächlichen Entscheidungen des Hostmodells bei beliebigen Chat-Nachrichten.

## Native Prüfung der Modellauswahl am 29. November

Gezielter Dispatch-Test mit der tatsächlich wirksamen persönlichen Konfiguration: Umsetzung `gpt-6-luna`, Reasoning `high`; Hauptchat `gpt-6.1-sol`, ebenfalls `high`. Ein frischer nativer Unteragent ohne übernommene Historie bearbeitete ausschließlich ein temporäres Testrepository. Drei zuerst fehlschlagende Verhaltenstests für `increment(value)` wurden nach minimaler Umsetzung erfolgreich; der Hauptchat führte die drei Tests unabhängig erneut erfolgreich aus. HEAD und Index des Fixtures blieben unverändert. Dies war kein vollständiger BTS-Planungs-/Review-/Integrationslauf.

Der Host protokolliert im `turn_context` des Unteragenten `01a2289b-ae01-7dc1-897f-591053eb70a2` ausdrücklich **`gpt-6-luna` und `high`**. Die Session-Metadaten verbinden ihn über `parent_thread_id` mit diesem Hauptchat; dessen aktueller `turn_context` nennt **`gpt-6.1-sol` und `high`**. Das ist zusätzliche Host-Evidenz neben dem angeforderten Spawn-Argument. Die Selbstauskunft des Workers blieb korrekt „unknown“, da ihm diese Host-Metadaten nicht vorlagen. Gelesen wurden nur die gezielt zugeordneten Session-Metadaten/Turn-Kontexte, keine fremden Chat-Inhalte oder Zugangsdaten.

Drei bestehende automatisierte Modellschutztests bestanden zusätzlich: falsches Umsetzungsmodell wird abgewiesen, eine gemeldete Modellabweichung blockiert den Lauf und Wiederaufnahme umgeht sie nicht. Bericht mit Test- und Host-Belegen: lokale, ignorierte Datei `dist/model-dispatch-check-2026-11-29.json`. Persönliche Konfiguration und produktive Projekte wurden nicht verändert. Der Test bestätigt die separate Modellauswahl in diesem Hostlauf; künftige Hoständerungen und andere Modellkombinationen sind damit nicht pauschal abgenommen.

## Desktop-Upload-Korrektur 0.1.1

Am 28./29. November meldete der Nutzer beim tatsächlichen Desktop-Upload von 0.1.0 **Expected a single plugin archive**. Die vorherige erfolgreiche CLI-Installation hat diesen Upload-Pfad nicht geprüft. Das alte Archiv enthielt eine Marketplace-Beschreibung, portable und Codex-Manifeste sowie ein übergeordnetes Verzeichnis; die konkrete Klassifikation im nicht zugänglichen Desktop-Importer bleibt unbestätigt.

0.1.1 erzeugt deshalb ein einzelnes Desktop-Plugin: nur `.codex-plugin/plugin.json` im Archivstamm, keine Marketplace-Datei, kein zweites Manifest und kein umschließendes Verzeichnis. Das Manifest wird aus der portablen Quelle erzeugt und deklariert die benötigte lokale Ausführung. Neue Regressionstests prüfen die eindeutige Struktur und den tatsächlich ausführbaren Helfer direkt nach dem Entpacken. Die folgenden ursprünglichen Gesamtlauf-Nachweise beziehen sich auf 0.1.0; der Desktop-Upload der neuen ZIP muss separat im Client bestätigt werden.

Am 29. November bestanden alle 10 Paket-/CLI-Tests auf macOS und alle 56 Tests im neu gebauten Compose-Testcontainer mit Python 3.11. Das entpackte 0.1.1-Archiv wurde über einen außerhalb des Archivs angelegten Test-Marketplace erfolgreich im mit der App gebündelten Codex installiert; der installierte Helfer meldete 0.1.1. Die Datei enthält 23 Einträge und genau ein Plugin-Manifest. Die persönliche Konfiguration wurde nicht verändert. Dies prüft das Plugin-Paket und den Codex-Loader, nicht den Upload-Dialog selbst.

## Desktop-Metadaten-Korrektur 0.1.2

Der tatsächliche Upload von 0.1.1 passierte die Strukturprüfung und meldete anschließend das fehlende Pflichtfeld `interface.developerName`. Auch `author.name` ist laut dokumentierten Upload-Anforderungen erforderlich. Beide Felder verwenden ab 0.1.2 die Projektbezeichnung **Better Token Saver**. Der neue Build-Vorabtest prüft die vom Paket verwendeten Pflichtfelder, Längen, Namen/Versionen, Kategorie sowie Listenformate und verhindert, dass ungültige Metadaten ein bestehendes Release überschreiben. Er ist keine vollständige Nachbildung des entfernten Upload-Dienstes; die tatsächliche Annahme muss weiterhin im Client bestätigt werden.

## Planungskontinuität und Frage-Dialoge 0.1.7

Der Nutzer meldete, dass eine zusätzliche Information während der Planung beantwortet wurde, danach aber keine weitere Planungsarbeit folgte. Der Screenshot belegt die Antwort, nicht den vollständigen Host-/Agentenablauf. Die Skill-Anweisungen und Verträge für Planung/Koordination verlangen jetzt ausdrücklich: aktive Originalaufgabe beibehalten, Zwischenfrage kurz beantworten, neue Fakten an denselben Planer zurückgeben und offene Planung im selben Turn fortsetzen. Notwendige Entscheidungen werden über verfügbare native Frage-Dialoge mit begründeter Empfehlung und echten Wahlmöglichkeiten eingeholt. Abbruch/Pause, notwendige Blockaden und vollständige Planabgabe bleiben zulässige Haltepunkte. Asynchrone Fragen dürfen nicht sofort durch eine Abschlussantwort verschwinden.

Dies ändert Anweisungen, nicht die Host-Dialogimplementierung oder Python-Laufzeit. Der tatsächliche mehrteilige Desktop-Ablauf muss weiterhin praktisch geprüft werden; Paket-/Strukturtests belegen ihn nicht.

12 Paket-/CLI-Tests, offizieller Skill-Validator, ZIP-Build und Diff-Formatprüfung bestanden. Die lokale Quelle wurde auf 0.1.7 aktualisiert; genau eine installierte, aktivierte BTS-Identität bestätigt. Installierter Plan-Skill, Planer-/Koordinatorreferenzen und englische README stimmen mit der Quelle überein.

## Anzeigename 0.1.6

Der Nutzer wünscht den Plugin-Anzeigenamen **Better Token Saver** ohne lokalen Zusatz. Die Quelle bleibt **BTS Lokal (Entwicklung)**. Beide Manifeste und Laufzeitversion sind auf 0.1.6 synchronisiert; die Kurzbeschreibung lautet wieder **Plan. Implement. Review.** Keine Änderung am Workflow oder an persönlichen Modellwerten.

## Lokale Quelle 0.1.5

Die doppelte lokale Anzeige entstand durch zwei Marketplace-Identitäten für denselben Plugin-Ordner. Der vorhandene Repository-Marketplace wird jetzt zentral als `better-token-saver-local` registriert; der zusätzliche persönliche Katalog ist gesichert und aus der automatischen Erkennung entfernt. Quelle: **BTS Lokal (Entwicklung)**; Plugin: **Better Token Saver · Lokal** mit unveränderter ID. Der tatsächliche appgebündelte Codex-Helfer meldet im Quellprojekt und aus `/private/tmp` genau einen BTS-Eintrag aus der lokalen Quelle. Die sichtbare Desktop-Anzeige ist erst nach Neustart separat zu prüfen.

0.1.5 wurde anschließend mit dem appgebündelten Helfer aus dieser Quelle installiert. In beiden Verzeichnissen genau ein BTS-Eintrag, installiert und aktiviert. Anzeigename im installierten Manifest und alle vier Skill-Dateien wurden mit der Quelle verglichen. 12 Paket-/CLI-Tests, Compose-Konfigurationsprüfung und ZIP-Build bestanden. Persönliche Modellkonfiguration wurde nicht bearbeitet.

## Bestehende Configure-Einstellungen 0.1.4

Auf Nutzerwunsch ergänzt: Bei vorhandener Konfiguration zuerst Bereich global/projektspezifisch wählen; anschließend alle drei Rollen besuchen. Gesetzte Rollen bieten Behalten (Standard) oder Ändern. Nur Ändern führt zu Modell und danach Reasoning. Fehlende Rollen starten direkt mit der Auswahl. Behalten erhält die Vererbung beziehungsweise bestehende Overrides; ohne Änderungen wird nicht geschrieben. Die Änderung betrifft die Skill-Anweisungen, nicht den Python-Laufzeitcode. Der tatsächliche Desktop-Dialog muss weiterhin vom Nutzer geprüft werden.

25 Konfigurations-/Plan-/CLI-/Pakettests bestanden im neu gebauten Compose-Testcontainer mit Python 3.11; der offizielle Skill-Validator akzeptiert den überarbeiteten Configure-Skill. Desktop-Interaktionen werden durch diese Tests nicht simuliert.

## Configure-Dialog 0.1.3

Der Nutzer bestätigte am 29. November die erfolgreiche Desktop-Installation von 0.1.2. Beim ersten Configure-Aufruf verschwand jedoch die Rückfrage und der Chat endete. Die genaue Ursache im Host-Dialog ist unbestätigt. Der überarbeitete Skill startet daher direkt die Modellauswahl und verlangt pro Rolle nacheinander Modell und Reasoning-Stufe, bevor die nächste Rolle folgt. Modelle und Effort-Optionen stammen aus den Host-Fähigkeiten; persönliche Einstellungen sind der Standard. Asynchrone Fragen bleiben bis zur Antwort offen; falls der Host dies nicht unterstützt, sind die eigentlichen Auswahlfragen als persistente Chatantwort zu stellen. Vor Antworten wird nichts gespeichert.

58 Tests bestanden im neu gebauten Python-3.11-Compose-Container, 12 Paket-/CLI-Tests auf macOS. Der offizielle Skill-Validator akzeptiert den überarbeiteten Skill (PyYAML nur temporär unter `/tmp`, keine neue Laufzeitabhängigkeit). Dies prüft Laufzeit, Paket und Skill-Struktur; das Auswahl- und Warteverhalten im tatsächlichen Desktop-Dialog ist noch nicht abgenommen. Keine persönlichen BTS-Einstellungen oder installierten Plugin-Caches geändert.

## Deterministische Prüfungen

Die Tests unter `tests/` verwenden temporäre Git-Repositories und echte Git-/Testprozesse. Sie decken Konfigurationsschichten und ungültige Werte, Referenzen und Pfadgrenzen, Abhängigkeiten, parallele Paketbereitschaft, rote/grüne Tests, veränderten Code nach Reviews, Reviewer-Unabhängigkeit, Korrekturen und die Übernahme ohne Änderung von HEAD und Index ab.

| Prüfung | Ergebnis |
|---|---|
| Gesamtsuite auf macOS / Python 3.14.4 | 53 Tests bestanden |
| Gesamtsuite über Docker Compose / Python 3.11 | 53 Tests bestanden |
| Compose-Konfiguration und tatsächlicher Abschlusszustand | gültig; Testcontainer erfolgreich beendet und entfernt |
| Vier Skills mit offiziellem Skill-Validator | bestanden |
| Reproduzierbarer ZIP-Build und relative Paketlinks | bestanden |

Die GitHub-Actions-Matrix für macOS/Linux und Python 3.11/3.14 ist eingerichtet. Die oben dokumentierten Abnahmeläufe wurden lokal ausgeführt; den aktuellen Remote-CI-Status am jeweiligen GitHub-Commit prüfen.

Gezielte Regressionen wurden vor der Korrektur reproduziert: veralteter Python-Bytecode zwischen Red/Green; fehlender Red-Nachweis; versteckte Worker-Commits; SIGINT/SIGTERM bei abgekoppelten Testprozessen; unterbrochene Planänderung; Modellabweichung bei Wiederaufnahme; alte Integrationstest-/Gesamtreview-Freigaben nach Planänderung. SIGKILL und Stromausfall können nicht durch Python-Signalbehandlung abgefangen werden; nach harten Abbrüchen sind Prozess- und Arbeitskopiestatus zu prüfen.

Der offizielle Skill-Creator-Validator hat alle vier Skills geprüft. Seine Entwicklungsabhängigkeit PyYAML wurde ausschließlich temporär installiert; die BTS-Laufzeit benötigt sie nicht. Der ZIP-Build ist reproduzierbar und prüft relative Dokumentationslinks sowie den Ausschluss von Git-Historie, Tests und Caches.

## Installationsprüfung

Der lokale Marketplace wurde mit dem tatsächlich installierten Codex CLI registriert und das Plugin über `plugin add` erfolgreich installiert. Dafür wurde ein getrenntes temporäres `CODEX_HOME` verwendet. Persönliche Plugin- oder Modellkonfiguration wurde nicht geändert.

Die genaue Darstellung der BTS-Skills in der Slash-Auswahl der persönlichen Desktop-Installation ist damit nicht bestätigt. Nach Installation im eigenen Profil ist gegebenenfalls ein neuer Chat beziehungsweise ein Neustart erforderlich. Der dokumentierte explizite Skill-Aufruf verwendet `$bts-plan` usw.

## Native Agentenprüfung

Ein eigenständiges Wegwerfprojekt enthält zwei unabhängige Pakete und einen abhängigen Verbraucher. Der Test verwendet explizite Modellanforderungen: Sol für Planung/Reviews und Luna für Umsetzung, jeweils mit frischem Kontext. Diese Testauswahl ist keine persönliche Modellvoreinstellung.

Der native Planungsagent hat tatsächliche Quellen und Referenzhashes geprüft und einen vom Helfer validierten Plan zurückgegeben. Zwei native Umsetzungagenten haben die unabhängigen Pakete mit Red-/Green-Nachweisen eingereicht; getrennte native Sol-Reviewer haben beide geprüft und freigegeben. Anschließend hat ein weiterer Luna-Agent das abhängige Paket auf der integrierten Basis umgesetzt; ein neuer Sol-Reviewer hat es geprüft. Die vier gemeinsamen Tests bestanden. Ein weiterer, frischer Sol-Agent hat das Gesamtreview durchgeführt, alle vier Tests und sechs zusätzliche Ganzzahlfälle unabhängig geprüft und ohne Befunde freigegeben.

Die finale Übernahme im Wegwerfprojekt wurde tatsächlich ausgeführt: Lauf `0db50ea623d14d04` meldet `completed`, alle drei Pakete sind integriert, alle vier Reviews bestanden. HEAD blieb `7865220250047ad515fb443559f0109a98a52ebf`, der Index unverändert. Die drei Quelldateien und neuen Tests lagen ausschließlich als lokale Änderungen vor. Der geprüfte Ergebnis-Digest ist `b7e5ba26ab90370f137f51c70b5f8fad22f45018f671709b53f3dc7ed74ca124`.

Die Werkzeuge akzeptieren die expliziten Modellanforderungen. Ein vom Host gesondert aufgelöster Modellname beziehungsweise Tokenverbrauch wurde nicht bereitgestellt; diese Werte bleiben unbekannt. Native verwaltete Worktrees benötigten teilweise schmale, genehmigte Sandbox-Freigaben für das Aufspielen geprüfter Kandidaten. BTS umgeht diese Freigaben nicht.

Der Test zeigte außerdem: Native Worktree-Erstellung kann den primären Ordner des aufrufenden Chats ändern. Der Koordinatorvertrag wurde deshalb angepasst: Worktrees werden ausschließlich durch die jeweiligen Unteragenten angelegt, auch der erste Integrationsstand. Die nativen Paket-/Reviewagenten haben ihre eigenen Worktrees erfolgreich erstellt, ohne den Hauptchat erneut umzustellen. Im Implementierungschat war der erste Integrationsworktree noch vom Hauptchat angelegt worden; dessen Rückstellung war über die vorhandenen Werkzeuge blockiert und die Desktop-Ansicht wegen eines gesperrten Macs nicht zugänglich. Sieben übrige Testworktrees wurden über den Host archiviert; der geschützte Integrationsworktree bleibt erhalten.

Eine zusätzliche unabhängige Helfer-Simulation hat den gesamten Drei-Paket-Ablauf mit einem Fehler nach Gesamtreview, Korrektur des ersten Pakets, Invalidierung des abhängigen dritten Pakets, Beibehaltung des zweiten Pakets, erneuten Reviews und finaler Übernahme durchgespielt. Dabei waren Agentenidentitäten und Reviewresultate synthetisch; dies ist getrennt vom nativen Test zu bewerten.

## Grenzen

Modellbasierte Reviews beweisen keine allgemeine Fehlerfreiheit. Der Helfer prüft Zustände und Artefakte; Skills sind keine harte Ablauf- oder Berechtigungsgrenze. Subagenten erben die Berechtigungen des Hauptchats. Initiale Red-Nachweise sind technisch erfasst; neue Regressionstests während Korrekturrunden werden zusätzlich durch Agentenauftrag und unabhängiges Review geprüft.

Keine produktive Anwendung wurde verändert oder deployed. Eine Veröffentlichung im öffentlichen Plugin-Verzeichnis wurde nicht durchgeführt. GitHub Copilot in VS Code und die Copilot Desktop-App sind in dieser Version noch nicht integriert oder abgenommen. Eine Tokenersparnis wird ohne belastbare Verbrauchs- und Vergleichsdaten nicht behauptet.
