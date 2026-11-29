# Better Token Saver (BTS)

Ein lokal installierbares Codex-Desktop-Plugin für sorgfältig referenzierte Umsetzungspakete, drei konfigurierbare Modellrollen und unabhängige Reviews.

**Ablauf:** Anforderung klären → Paketplan → deine Freigabe → Paket-Agenten mit Tests → unabhängige Paketreviews → Integrationstests → unabhängiges Gesamtreview → lokale Änderungen.

## Voraussetzungen

- Codex Desktop mit nativen Subagenten, frischen Kontexten, expliziter Modellauswahl und verfügbaren Worktree-Werkzeugen. Host- und Kontoberechtigungen gelten weiterhin.
- macOS oder Linux, Python **3.11+** und Git **2.31+** auf dem Ausführungshost. Keine pip-Pakete erforderlich.
- Das Zielprojekt besitzt einen Git-Commit. Planung darf lokale Vorarbeiten berücksichtigen; Umsetzung startet erst aus einem sauberen Checkout ohne ungeklärte staged/unstaged/untracked Dateien.
- Version 1 unterstützt keine Git-Submodule. Arbeitskopien liegen im vom Host bereitgestellten lokalen Dateisystem.

BTS ist ausdrücklich ein lokales Plugin ohne Serverdienst, eigene Authentifizierung, Datenbank oder API-Schlüssel. Es ist nach Nutzerentscheidung von der Compose-/Deploy-Cockpit-Pflicht ausgenommen. Docker ist optional für Entwicklungstests. Die entsprechenden Vorgaben der **bearbeiteten Anwendungen** bleiben verbindlich.

## Installation

### Direkt in der Desktop-App (empfohlen)

1. Im Bereich **Plugins** auf **Hinzufügen → Plugin-Archiv hochladen** klicken.
2. Die Datei `dist/better-token-saver-0.1.2.zip` auswählen und dem Installationsdialog folgen.
3. Einen neuen Codex-Chat im gewünschten Zielprojekt öffnen und `$bts-configure` aufrufen, um die drei Modelle zu wählen.
4. Mit `$bts-plan` und der Anforderung starten.

Es ist keine separate CLI-Installation erforderlich. Das Upload-Archiv enthält genau ein Plugin mit `.codex-plugin/plugin.json` direkt im Archivstamm, den vier Skills und ihrer lokalen Laufzeit. Es enthält keine Marketplace-Beschreibung, kein zweites Manifest und keinen übergeordneten Paketordner. Das Desktop-Plugin benötigt Python und Git auf dem Computer gemäß den Voraussetzungen oben.

Version 0.1.0 wurde in einem isolierten CLI-Profil getestet, vom Desktop-Upload jedoch mit **Expected a single plugin archive** abgewiesen. Version 0.1.1 passierte diese Prüfung, wurde aber wegen des fehlenden `interface.developerName` abgewiesen. 0.1.2 ergänzt die benötigten Herausgeberfelder `author.name` und `interface.developerName`; der Build prüft Pflichtfelder, Textlängen, Kategorie und Listenformate vor dem Erstellen des Archivs. Als Herausgeberbezeichnung wird der Projektname **Better Token Saver** verwendet. Bitte für diesen Installationsweg die ZIP ab 0.1.2 verwenden. Der tatsächliche Upload-Dialog muss die Installation noch bestätigen; eine lokale Strukturprüfung ersetzt diese Bestätigung nicht.

### Alternative: Marketplace aus dem Quellcheckout

Dieses Repository ist zugleich ein lokaler Marketplace. Es enthält `plugin.json` und `.agents/plugins/marketplace.json`. Diese Marketplace-Dateien gehören zum Quellcheckout und werden nicht in das Desktop-Upload-Archiv gepackt.

1. Repository lokal bereitstellen.
2. Den absoluten Verzeichnispfad als lokale Marketplace-Quelle registrieren:

   ```sh
   codex plugin marketplace add "/absoluter/pfad/better-token-saver"
   ```

3. Im Plugin-Verzeichnis von Codex Desktop die Quelle **Better Token Saver** auswählen und das gleichnamige Plugin installieren/aktivieren. Je nach Clientstand ist ein Neustart oder ein neuer Chat nötig.
4. Im gewünschten Zielprojekt `$bts-configure` aufrufen und die drei Modellrollen wählen. Danach `$bts-plan` mit der Anforderung starten.

Die Skills heißen `bts-configure`, `bts-plan`, `bts-status` und `bts-resume`. Sie erscheinen in unterstützten Clients in der Slash-Auswahl; deren genaue Darstellung oder Namensqualifizierung ist hostabhängig. Der explizite Codex-Skill-Aufruf ist `$bts-plan` usw. BTS überschreibt den eingebauten `/plan`-Befehl nicht.

Quellcode-Repository: [sl4ng3r/better-token-saver](https://github.com/sl4ng3r/better-token-saver). Der Repository-Marketplace kann über `codex plugin marketplace add sl4ng3r/better-token-saver` eingebunden werden. Ein Quellcode-Push richtet keine automatische Plugin-Synchronisierung ein und veröffentlicht das Plugin nicht im öffentlichen OpenAI-Plugin-Verzeichnis.

### Updates und Deinstallation

Den Checkout beziehungsweise das entpackte Plugin durch die neue Version ersetzen, die lokale Marketplace-Quelle aktualisieren und das Plugin über die unterstützten Clientaktionen aktualisieren/neuladen. Bei Git-Quellen kann `codex plugin marketplace upgrade better-token-saver-local` verwendet werden. Danach einen neuen Chat starten, wenn der Client Skills nicht live neu lädt. Versionen und Paketformat werden bei jedem Release gemeinsam aktualisiert.

Deinstallation über die Plugin-Verwaltung beziehungsweise `codex plugin remove --help` für die Syntax des installierten Clients. BTS-Konfiguration, `.bts/runs/` und native Worktrees werden dabei nicht automatisch gelöscht; sie können noch Arbeitsstände enthalten. Zur Worktree-Bereinigung die Archivierungs-/Cleanup-Funktion des Hosts verwenden, niemals einen veränderten Worktree blind löschen.

## Nutzung und Modelle

| Aufruf | Ergebnis |
|---|---|
| `$bts-configure` | Persönliche Modellvorgaben und optionale Projektüberschreibungen bearbeiten |
| `$bts-plan` | Anforderungen klären, Auswirkungen untersuchen und Paketplan zur Freigabe erstellen |
| `$bts-status` | Fortschritt, Tests, Reviews, Blockaden und bekannte Verbrauchsdaten anzeigen |
| `$bts-resume` | Einen genehmigten Lauf nach Zustandsprüfung fortsetzen |

Die drei Rollen sind `planner`, `implementer`, `reviewer`. Paket- und Gesamtreviews verwenden dieselbe Reviewer-Modellrolle, aber jeweils eigene neue Agenten. Die Modelle müssen im jeweiligen Host und Konto verfügbar sein. Es gibt keine heimlichen Ersatzmodelle. Das Modell des koordinierenden Hauptchats bleibt eine Codex-Einstellung.

Globale Vorgaben: `$XDG_CONFIG_HOME/better-token-saver/config.json`, sonst `~/.config/better-token-saver/config.json`. Projektüberschreibungen: `.bts/config.json`. Der Konfigurationsdialog zeigt Herkunft und wirksame Werte. [Konfigurationsbeispiel](examples/config.example.json) enthält Platzhalter, keine vorkonfigurierten Modellentscheidungen.

Maximal drei BTS-Agenten arbeiten standardmäßig gleichzeitig, soweit der Host dies zulässt. Unabhängige Pakete erhalten getrennte Worktrees. Gemeinsame Schreib-/Lesebereiche und Ressourcen werden über Abhängigkeiten geordnet. Zustandsänderungen und Testkommandos werden durch den Helfer serialisiert; die eigentliche Implementierung kann parallel erfolgen.

Ein Plan enthält Originalanforderung, Entscheidungen, Abnahmebedingungen und pro Paket konkrete Umsetzungsschritte, Datei-/Symbolreferenzen mit SHA-256 und Ausschnitten, Auswirkungen, Schreibbereiche, Tests und Abhängigkeiten. Ein kleineres Modell muss die Architektur nicht erneut entwerfen. Es muss lokale Fakten trotzdem prüfen und Widersprüche eskalieren.

Nach Planfreigabe starten Umsetzung und Reviews. Technische Bugs werden automatisch korrigiert und frisch geprüft. Fachliche Unklarheiten werden zurückgefragt. Drei Korrekturversuche ohne Fortschritt führen zu einer diagnostizierten Pause. Ein aktiver nativer Planmodus wird respektiert; BTS wechselt ihn nicht selbst.

## Daten und sichere Übernahme

Laufdaten liegen unter `.bts/runs/<id>/` und werden durch eine eigene Ignore-Datei aus Git gehalten. Sie enthalten Plan-/Konfigurationssnapshots, Git-Baselines, Patches, Tests, Reviews und Ereignisse. Das sind gegebenenfalls vertrauliche Projektdaten; der Benutzer kontrolliert ihre Aufbewahrung. Nicht ins Repository einchecken.

Der ursprüngliche Arbeitsordner bleibt während der Umsetzung unverändert. Die abschließend geprüfte Änderung wird erst nach aktuellen Integrationstests und bestandenem Gesamtreview übernommen. Ändert sich der ursprüngliche Checkout zwischenzeitlich, wird die automatische Übernahme verweigert. Vorhandene Nutzerarbeiten werden weder gestasht noch zurückgesetzt. BTS erzeugt keine Commits, Pushes oder Deployments. Neue Ergebnisdateien bleiben untracked, der bestehende Git-Index bleibt erhalten.

Fehlgeschlagene Läufe und alte Worktrees werden als Beleg und zur Wiederaufnahme erhalten. Korrekturen nach Integration erstellen einen neuen Integrationsworktree und invalidieren abhängige Pakete; alte Arbeitsstände bleiben verfügbar.

## Entwicklung und Prüfungen im Quellcheckout

```sh
python3 -m unittest discover -v
python3 scripts/bts.py --help
python3 scripts/build_release.py
```

Die Desktop-Upload-ZIP liegt unter `dist/`. Sie enthält nur ein Codex-Manifest, Plugin-Laufzeit, Skills, Referenzen und Dokumentation; keine Marketplace-Kataloge, Tests, Caches, Git-Historie oder lokalen Einstellungen. Der Build erzeugt das einzelne Codex-Manifest aus der portablen Quelldefinition und ist bei identischem Inhalt reproduzierbar.

Optional mit Docker:

```sh
docker compose config --quiet
docker compose run --build --rm tests
```

Der Compose-Dienst ist ausschließlich ein beendbarer Testlauf. Er benötigt keine Ports, Healthchecks, persistenten Daten oder Restart-Schleifen. Es gibt keinen BTS-Serverdienst, den Deploy Cockpit installieren müsste. `.env.example` enthält keine Geheimnisse.

Die automatisierten Tests arbeiten mit temporären Git-Repositories und prüfen Konfiguration, Referenzen, DAG/Parallelität, TDD, Testfehler, unabhängige Reviews, Reviewalterung, Korrekturen, binäre Patches und Übernahme ohne Änderung von HEAD/Index. Modellbasierte Tests sind gesonderte Verhaltenstests und kein deterministischer Beweis für alle künftigen Modellentscheidungen. Hinweise zur tatsächlichen Abnahme stehen in [VALIDATION.md](VALIDATION.md).

Für Helfer-Details siehe [Formate](references/formats.md) und [Koordinatorablauf](references/workflow.md). Ein synthetisches Drei-Paket-Projekt kann mit `python3 scripts/smoke_fixture.py` erzeugt werden; dieses Skript erstellt ausschließlich im angegebenen/neuen Testverzeichnis einen lokalen Fixture-Commit, ruft aber keine Modelle auf und genehmigt keine Produktänderung.

## Grenzen und spätere Copilot-Adapter

Skills geben Anweisungen; sie sind keine unveränderliche Ablaufmaschine. Die Python-Prüfungen sichern die tatsächlich darüber ausgeführten Schritte. Native Subagenten erben Hostberechtigungen: ein Reviewer-Auftrag schafft keine eigene Betriebssystem-Schreibsperre. Änderungen an geprüftem Quellcode werden erkannt, aber BTS ist kein Sandbox-System für feindliche Agenten.

Mehr Agenten und Reviews können **mehr** Tokens verbrauchen. BTS zeigt angeforderte Modelle und tatsächlich vom Host gemeldete Beobachtungen getrennt an. Fehlende Tokenzahlen bleiben unbekannt; Teilwerte schließen den Koordinator nicht ein und beweisen keine Kostenersparnis.

Version 1 richtet sich an Codex Desktop. GitHub Copilot in VS Code und die Copilot Desktop-App sind spätere Adapterziele. Gemeinsame Formate und Python-Mechanik sind vorbereitet; native Tools, Modellbezeichner, Slash-Registrierung und Berechtigungsfunktionen müssen dort jeweils integriert und geprüft werden. BTS behauptet aktuell keine vollständige Copilot-Unterstützung.
