# Abnahme von BTS

Stand: 28. November 2026. Lokale Entwicklung auf macOS mit Python 3.14.4, Git 2.53.0 und Codex CLI 0.171.0-alpha.13.2. Der optionale Compose-Test verwendet Python 3.11 auf Linux.

## Desktop-Upload-Korrektur 0.1.1

Am 28./29. November meldete der Nutzer beim tatsächlichen Desktop-Upload von 0.1.0 **Expected a single plugin archive**. Die vorherige erfolgreiche CLI-Installation hat diesen Upload-Pfad nicht geprüft. Das alte Archiv enthielt eine Marketplace-Beschreibung, portable und Codex-Manifeste sowie ein übergeordnetes Verzeichnis; die konkrete Klassifikation im nicht zugänglichen Desktop-Importer bleibt unbestätigt.

0.1.1 erzeugt deshalb ein einzelnes Desktop-Plugin: nur `.codex-plugin/plugin.json` im Archivstamm, keine Marketplace-Datei, kein zweites Manifest und kein umschließendes Verzeichnis. Das Manifest wird aus der portablen Quelle erzeugt und deklariert die benötigte lokale Ausführung. Neue Regressionstests prüfen die eindeutige Struktur und den tatsächlich ausführbaren Helfer direkt nach dem Entpacken. Die folgenden ursprünglichen Gesamtlauf-Nachweise beziehen sich auf 0.1.0; der Desktop-Upload der neuen ZIP muss separat im Client bestätigt werden.

Am 29. November bestanden alle 10 Paket-/CLI-Tests auf macOS und alle 56 Tests im neu gebauten Compose-Testcontainer mit Python 3.11. Das entpackte 0.1.1-Archiv wurde über einen außerhalb des Archivs angelegten Test-Marketplace erfolgreich im mit der App gebündelten Codex installiert; der installierte Helfer meldete 0.1.1. Die Datei enthält 23 Einträge und genau ein Plugin-Manifest. Die persönliche Konfiguration wurde nicht verändert. Dies prüft das Plugin-Paket und den Codex-Loader, nicht den Upload-Dialog selbst.

## Desktop-Metadaten-Korrektur 0.1.2

Der tatsächliche Upload von 0.1.1 passierte die Strukturprüfung und meldete anschließend das fehlende Pflichtfeld `interface.developerName`. Auch `author.name` ist laut dokumentierten Upload-Anforderungen erforderlich. Beide Felder verwenden ab 0.1.2 die Projektbezeichnung **Better Token Saver**. Der neue Build-Vorabtest prüft die vom Paket verwendeten Pflichtfelder, Längen, Namen/Versionen, Kategorie sowie Listenformate und verhindert, dass ungültige Metadaten ein bestehendes Release überschreiben. Er ist keine vollständige Nachbildung des entfernten Upload-Dienstes; die tatsächliche Annahme muss weiterhin im Client bestätigt werden.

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
