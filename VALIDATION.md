# Abnahme von BTS

Stand: 28. November 2026. Lokale Entwicklung auf macOS mit Python 3.14.4, Git 2.53.0 und Codex CLI 0.171.0-alpha.13.2. Der optionale Compose-Test verwendet Python 3.11 auf Linux.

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
