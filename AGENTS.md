# Better Token Saver (BTS)

Projektwissen und verbindliche Arbeitshinweise, Stand 17. Dezember 2026. Details: [README.md](README.md), [VALIDATION.md](VALIDATION.md) und die unten verlinkten Rollenverträge.

## Identität und Auftrag

- Projektname, Ordner und Plugin-ID bleiben **better-token-saver**. Die erwogene Umbenennung in `token-optimizer` wurde vom Nutzer ausdrücklich zurückgenommen.
- GitHub-Ziel: `git@github.com:sl4ng3r/better-token-saver.git`; Web: https://github.com/sl4ng3r/better-token-saver. Ein Quellcode-Push ist keine Veröffentlichung im öffentlichen Plugin-Verzeichnis.
- Aktuelle Paket-/Laufzeitversion: **0.1.20**. Keine Lizenz oder öffentliche Plugin-Freigabe wurde vereinbart.
- Zuerst **Codex Desktop**, später **GitHub Copilot in VS Code und die Copilot Desktop-App**. Copilot ist noch nicht implementiert; keine vorhandene Copilot-CLI-Integration behaupten.
- Der Nutzer verwendet die Desktop-App und braucht einfache Installationsschritte ohne vorausgesetzte separate CLI-Installation.

## Produktentscheidungen

Ein starker Planungsagent untersucht Auswirkungen und erstellt vollständige Pakete, die kleinere Umsetzungsmodelle ohne neue Architekturentscheidungen bearbeiten können. BTS startet ausschließlich auf ausdrücklichen Aufruf und überschreibt weder den eingebauten `/plan`-Befehl noch den nativen Berechtigungs-/Planmodus.

Genau drei konfigurierbare Modellrollen: `planner`, `implementer`, `reviewer`. Alle Paketumsetzungen nutzen die Umsetzungsrolle. Paket-, Gesamt- und eigenständige Reviews nutzen dieselbe Review-Modellrolle, jeweils mit frischem Agenten/Kontext. Der Hauptchat koordiniert mit seinem Hostmodell; keine vierte BTS-Einstellung. Keine stillen Ersatzmodelle und keine erfundene Modellverfügbarkeit.

| Skill | Zweck |
|---|---|
| `$bts-configure` | Drei Modelle, optionale Reasoning-Stufen, Parallelitätsgrenze und globale/Projekt-Vorgaben konfigurieren |
| `$bts-plan` | Anforderungen klären, Repository untersuchen und Paketplan zur Nutzerfreigabe erstellen |
| `$bts-review` | Beschriebenen Umfang mit einem eigenen Review-Agenten prüfen und Befunde melden |
| `$bts-status` | Lauf, Pakete, Tests, Reviews und Blockaden anzeigen |
| `$bts-resume` | Genehmigten Lauf nach Zustandsprüfung fortsetzen |

Die Skills sind ausdrücklich aufzurufen (`allow_implicit_invocation: false`). Slash-Auswahl und Namensqualifizierung sind hostabhängig; `$bts-…` ist der dokumentierte Codex-Aufruf.

## Architektur und Einstiegspunkte

Python **>=3.11**, Git **>=2.31**, macOS/Linux; Laufzeit ohne externe Python-Pakete, API-Schlüssel, eigene Modellaufrufe oder Serverdienst.

| Bereich | Verantwortung |
|---|---|
| `plugin.json` | Kanonische portable Identität, Version und OpenAI-Erweiterung |
| `.codex-plugin/plugin.json` | Kompatibilitätsmanifest im Quellcheckout; Version/Herausgeber konsistent halten |
| `.agents/plugins/marketplace.json` | Repository-Marketplace `better-token-saver-local`; gehört nicht in die Upload-ZIP |
| `skills/` | Fünf explizite Skills; `agents/openai.yaml` enthält UI-/Aufruf-Metadaten |
| [bts/core.py](bts/core.py) | Konfiguration, Planprüfung, Git-Snapshots, Laufzustände, Tests, Reviewnachweise und Patch-Übernahme |
| [bts/planning.py](bts/planning.py) | Validierte, versionierte Planablage und vollständiger lesbarer Detailplan |
| [bts/cli.py](bts/cli.py) | JSON-Kommandos; Einstieg `scripts/bts.py`, ohne pip-Installation |
| `references/` | [Koordinator](references/workflow.md), [Planung](references/planner.md), [Umsetzung](references/implementer.md), [Reviews](references/reviewer.md), [Formate](references/formats.md) |
| `scripts/build_release.py` | Deterministisches Desktop-Archiv und lokale Metadaten-Vorabprüfung |

Der Helfer steuert keine Modelle. Die Skills nutzen tatsächliche native Hostwerkzeuge für Spawn, Nachrichten, Warten und Worktrees. Kein stiller Ersatz durch verschachtelte CLI-Prozesse, API-Abrechnung oder neue normale Sidebar-Chats.

## Ablauf und Übergabevertrag

- Ab 0.1.20 enthält der verständliche Nutzerplan im Chat alle vereinbarten fachlichen Punkte aus ursprünglichem Auftrag und späteren Klärungen, nach Paketen gruppiert. Keine feste Satz-/Punktbegrenzung und keine Kürzung auf Paketziele. Planer und Koordinator gleichen fachliche Punkte über Quelle/Entscheidung → Paket → tatsächliche Chat-Aussage → Detailabnahme/Test ab; fehlende oder widersprüchliche Punkte blockieren die Freigabevorlage. Fachliche Regeln, Grenzen, Rand-/Fehlerfälle und Ausnahmen gehören in den Nutzerplan, Implementierungsmechanik in den vollständigen Detailplan. Der Link benennt ausdrücklich `plan.md`; `examples/user-plan.example.md` zeigt die Darstellungsform.

- Ab 0.1.19 liefert `$bts-plan` eine verständliche Paketübersicht im Chat plus verlinkten Detailplan. `references/planning-quality.md` verlangt vertiefte Auswirkungs-/Randfallanalyse, Klärung wesentlicher Entscheidungen, konkrete Umsetzungsaufträge und einen gesonderten Vollständigkeitscheck samt Anforderungs-/Paket-/Testzuordnung. Der Detailplan ist ein technisch vollständiger Agentenauftrag, auf möglichst fehlerarme Ausführung optimiert; technische Informationen nicht für menschliche Lesbarkeit verkürzen. `plan save --file JSON --notes-file MD` validiert und speichert vor Umsetzungsfreigabe ein neues, selbst ignoriertes `.bts/plans/<id>/plan.md` samt vollständigem `plan.json`, ohne Laufstart. Pfade/Hashes in Chat/Übergaben behalten; vor Ausführung den exakt freigegebenen Stand prüfen. Planmodus-Schreibverbote bleiben verbindlich; keine erfundenen Links.

- Ab 0.1.18 erkennt `$bts-review` umfassende Anwendungsreviews an der Absicht, ohne festen Wortlaut. Der Reviewer erhält `references/application-review.md`: Komponenten erfassen, Hauptabläufe über Schichtgrenzen verfolgen, Fehler-/Sicherheitsfälle, Datenhaltung und Deployment prüfen. Prüfabdeckung mit Belegen und Lücken berichten; bei offenen Bereichen denselben Reviewer fortsetzen oder Ergebnis ausdrücklich als teilweise kennzeichnen. Eng begrenzte Prüfaufträge bleiben begrenzt; kein automatisches Nachreview nach Fixes.

- Ab 0.1.17 endet ein eigenständiges `$bts-review` mit dem Bericht. Ein anschließender Fixauftrag erlaubt normale Umsetzung und Tests, aber kein automatisches Nachreview oder Reviewangebot. Erneutes eigenständiges Review nur auf ausdrücklichen Prüfauftrag. Automatische Korrekturreviews bleiben im freigegebenen `$bts-plan`-Lauf (auch nach passendem Resume) verpflichtend. Diese Grenze bei Zusammenfassungen/Übergaben erhalten.

- Ab 0.1.16 erinnert der Abschluss eines BTS-Laufs im selben Chat an das einmalige Angebot beim nächsten Änderungswunsch. Das gilt auch nach Wiederaufnahme und lokalen Abschlussprüfungen. Auch ein Änderungswunsch zum gerade erledigten Feature löst die Rückfrage aus.

- Ab 0.1.15 können Paket- und Integrationstests mit `required_cases` Nachweise für einzelne Pflichtfälle verlangen. Bei wiederholten Fehlern präzisiert der Planer die Konvention samt Regressionen im Korrekturauftrag für denselben Umsetzungsagenten. Der Koordinator nutzt längere unterbrechbare Agentenwartezeiten, soweit der Host sie zulässt, und reicht Browserbelege als Ergebnisse und Dateipfade weiter.

- Ab 0.1.13 zeigen kurze Sätze im Hauptchat die bestätigten Übergaben zwischen Planung, Umsetzung, Review und Korrektur sowie Abschlussprüfungen und Blockaden. Die Meldung erscheint vor dem nächsten Warten und nutzt vorhandene Nachweise ohne zusätzliche Statusabfrage. Ab 0.1.14 steht 🤖 vor jeder genannten Agentenrolle. Bei der Übergabe bekommt jede Rolle eine eigene Zeile. Nur die Rolle mit Modell und Denkaufwand steht fett.

- Ab 0.1.12 wartet der Koordinator auf native Agentenereignisse und liest den Helferstatus an Zustandsübergängen. Browserfälle haben einen ausführenden Agenten je Prüfschritt, der kurze Ergebnisse und Dateipfade liefert. Review-Kontext nutzt `run context --review ID --compact`: Prüfprotokolle sind referenziert, für gezielte Nachprüfung aber weiterhin vollständig verfügbar. Korrekturen bündeln bestätigte Befunde je Verhalten. Frische Paketreviews, Gesamtreview und Prüfungen des aktuellen Digests bleiben erforderlich.

- `$bts-review` fragt bei fehlendem Umfang zuerst nach dem Prüfauftrag. Es nutzt das effektive Review-Modell des Zielprojekts für genau einen frischen nativen Agenten, prüft nur lesend im gewählten Checkout und liefert Befunde. Es braucht keinen Paketplan, legt keinen BTS-Lauf an und verändert keine Freigaben oder den Planungszustand im Chat.

- Ab 0.1.9 chatbezogener Lebenszyklus: Nur nach erfolgreichem `completed` des eigenen aktiven Laufs wird eine einmalige Rückfrage beim nächsten neuen Arbeitsauftrag vorgemerkt. Danke/Verständnis-/Statusfragen verbrauchen sie nicht. Nativer Ja/Nein-Dialog mit Nein vorausgewählt, keine Ausführung vor Antwort, keine doppelte Frage während `pending`. Ja startet einen neuen Plan für den gemerkten Auftrag mit separater Umsetzungsfreigabe. Nein setzt `dormant` und bearbeitet den Auftrag normal; spätere normale Nachrichten bleiben ohne BTS-Angebot. Nur ausdrückliches `$bts-plan` aktiviert erneut; Configure/Status nicht. Resume kann nur einen passenden eigenen unfertigen Lauf fortsetzen. Zustand samt Repo/Lauf und offenem Auftrag im Chat/Summary erhalten, nie projektweit/global speichern. Andere Chats starten `inactive`. Keine neue Host-Sperre oder Event-Hook-Garantie.

- Ab 0.1.8 ist die Umsetzungsrolle ausschließlich für konkrete Arbeitspakete eines vollständigen freigegebenen Paketplans reserviert. Vor jedem Spawn/Neuauftrag Originalrepo, freigegebenen Lauf, Paket-ID, aktuellen Status/Referenzen/Abhängigkeiten und kompletten Paketkontext prüfen, auch bei initialem Integrationssetup und Ersatzagenten/Korrekturen. Keine Umsetzungsagenten für offene Analyse, Planerstellung oder normale Folgeaufgaben. Configure/Status aktivieren keine Agenten; die Modellwahl ist kein Standard für gewöhnliche Chat-Aufgaben. Ohne passenden Paketplan planen lassen, keine Freigabe erfinden. Normales Codex-Delegationsverhalten außerhalb BTS bleibt Sache des Hosts.

- Ab 0.1.7 bleibt die Planung bei Zwischenfragen, Screenshots und zusätzlichen Informationen aktiv: kurz antworten, relevante Fakten an denselben Planer weitergeben, dann ohne erneutes „weiter“ mit offener Analyse fortfahren. Rückfragen über native Dialoge mit sinnvollen Alternativen und begründeter Empfehlung zuerst; echte Antworten abwarten, asynchrone Formulare nicht durch sofortigen Turnabschluss schließen. Nur expliziter Stopp/Aufgabenwechsel, konkrete notwendige Blockade oder vollständiger Plan zur Freigabe beenden/unterbrechen die Planung. Planmodus-Schreibverbote und Umsetzungsfreigabe bleiben verbindlich.

1. Planungsagent mit konfiguriertem Modell und frischem Kontext starten. Projektanweisungen, Einstiegspunkte, Aufrufer, Schnittstellen, Fehlerfälle, Datenhaltung, Tests und Deployment-Auswirkungen tatsächlich untersuchen; fachliche Unklarheiten rückfragen.
2. Pakete enthalten Ziel/Abnahmebedingungen, Ausgangsrevision, relative Datei-/Symbolreferenzen mit exakten Ausschnitten und SHA-256, Auswirkungen, festgelegte Schritte, Schreib-/Testpfade, Prüfkommandos, Abhängigkeiten und Eskalationsbedingungen. Zeilennummern allein reichen nicht. Neue Dateien brauchen bestehende Architekturanker.
3. Vollständigen Plan vorlegen und **explizite Nutzerfreigabe** abwarten. Im nativen Planmodus keine Umsetzung oder verbotenen Schreibzugriffe; BTS schaltet ihn nicht selbst um.
4. Umsetzung nur aus sauberem Git-Stand mit vorhandenem Commit. Unabhängige Pakete in getrennten Worktrees, standardmäßig höchstens drei aktive BTS-Agenten, zusätzlich begrenzt durch den Host. Gemeinsame Schreib-/Lesebereiche und Ressourcen über Abhängigkeiten ordnen.
5. Tests zuerst: geplante Regression muss aus dem vorgesehenen Grund scheitern, dann implementieren und erfolgreich testen. Danach neuer unabhängiger Reviewer mit Anforderungen, tatsächlichem Diff und Testnachweisen; keine Übernahme der Implementierer-Selbsteinschätzung.
6. Bestätigte technische Fehler automatisch beheben und frisch prüfen; fachliche Entscheidungen zurückfragen. Drei fortschrittslose Korrekturversuche führen zur Diagnose/Blockade, nicht zu einer pauschalen Begrenzung aller Korrekturen auf drei Runden.
7. Akzeptierte Pakete seriell integrieren, Integrationstests ausführen, neuen Gesamtreviewer für Originalanforderung und Zusammenspiel starten. Nach Korrekturen betroffene Pakete/Abhängigkeiten, Integrationstests und Gesamtreview erneuern.
8. Nur den aktuell geprüften Gesamtpatch in den unveränderten ursprünglichen Checkout übernehmen. Ergebnis sind lokale Änderungen; neue Dateien bleiben untracked. Kein automatischer Commit, Stash, Reset, Push oder Deployment durch den BTS-Lauf.

Technische Planänderungen dürfen freigegebene Produktentscheidungen und Abnahmebedingungen nicht ändern. Frühere Pläne werden archiviert und Integrationstest-/Gesamtreview-Freigaben invalidiert. Neue fachliche Anforderungen/Paketanzahlen brauchen eine neue Freigabe. Bei Korrektur integrierter Pakete bleiben alte Worktrees erhalten; abhängige Pakete werden auf aktualisierter Basis neu bearbeitet.

## Worktrees, Sicherheit und Git

- **Native Worktrees ausschließlich in Unteragenten anlegen**, auch den ersten Integrationsworktree. `create_worktree` kann den primären Ordner des aufrufenden Chats umstellen. Beim ersten Test passierte dies im Hauptchat; der Vertrag wurde anschließend korrigiert.
- Originales Zielrepository und Run-ID in jeder Übergabe ausdrücklich mitgeben. Helfer immer mit `--repo <ursprünglicher-checkout>` aufrufen, auch wenn der Agent in einem anderen Worktree arbeitet. Nicht blind dem aktuellen Chatordner vertrauen.
- `bts-smoke-integration/repo` ist ein Wegwerf-Testcheckout, **nicht der BTS-Quellcode**. Dieser Chat kann noch darauf zeigen. Projektänderungen gehören in den ursprünglichen `better-token-saver`-Checkout.
- Native Worktree-Werkzeuge bevorzugen; CLI-Fallback nur bei fehlenden Hostwerkzeugen und autorisierter Aktion. Verwaltete Worktrees über die Host-Archivierung bereinigen; niemals veränderte Worktrees zwangsweise löschen. Der primäre Checkout kann gegen Archivierung geschützt sein.
- Vor größeren Änderungen Git-Status lesen und Vorarbeiten bewahren. Für Arbeiten am BTS-Projekt Commits/Pushes nur bei ausdrücklichem Auftrag; die Freigabe zum Pushen dieses Quellrepositories erlaubt nicht, künftig Zielanwendungen automatisch zu pushen. Keine leeren Commits oder Force-Pushes.
- Unabhängige Agentenidentitäten und aktuelle Digests beachten. Ein Review gilt nur für den geprüften Stand. Host-gemeldete Modellabweichungen blockieren; echte Beobachtungen nicht durch gewünschte Werte ersetzen.
- Subagenten erben die Hostberechtigungen. Reviewer-Anweisungen sind keine eigene Betriebssystem-Schreibsperre. Der Helfer erkennt Quelländerungen im Review-Worktree, ist aber keine Sandbox gegen feindliche Agenten.
- SIGINT/SIGTERM während Tests beenden und ernten die Test-Prozessgruppe vor Freigabe der Laufsperre. Nach SIGKILL/Stromausfall zusätzlich überlebende Prozesse und Arbeitsstände prüfen. Git-Submodule werden in v1 nicht unterstützt.
- Keine superpowers-Workflows ohne ausdrücklichen Nutzerauftrag in der aktuellen Session. Kritisch und testgetrieben arbeiten. Keine Geheimnisse oder sachfremden privaten Dateien einchecken.

## Konfiguration und Datenhaltung

- Configure ab 0.1.4: Ohne Einstellungen direkt Modell → Reasoning je Rolle. Bei vorhandenen (auch teilweisen) Einstellungen zuerst Global, Projektspezifisch oder Nichts ändern wählen; Nichts ändern beendet ohne Schreibzugriff, dann alle drei Rollen besuchen: Behalten (vorausgewählt) oder Ändern; nur Ändern führt zur Modell-/Reasoning-Auswahl. Fehlende Rollen direkt einrichten. Global bezieht sich auf persönliche Werte, Projekt auf effektive Werte mit Herkunft. Behalten bewahrt Projektvererbung; alle behalten führt zu keinem Schreibzugriff. Jede Frage braucht eine echte Antwort.

- Persönlich: `$XDG_CONFIG_HOME/better-token-saver/config.json`, sonst `~/.config/better-token-saver/config.json`. Projektüberschreibungen: `.bts/config.json`. Projektwerte überschreiben einzelne persönliche Werte; Herkunft und effektive Werte anzeigen. Nur BTS-eigene Einstellungen schreiben.
- Konfiguration, Plan und Laufzustand verwenden `schema_version: 1`. Aktive Läufe speichern ihre Konfiguration; spätere Konfigurationsänderungen gelten für neue Läufe. Keine Modelle vorwählen, die nur im Test benutzt wurden.
- Pläne des **Zielprojekts**: `.bts/plans/<id>/`, selbst ignoriert, mit `plan.md` und `plan.json`. Keine Ausführungsfreigabe/Laufdaten, keine geheimen Inhalte hinzufügen; ältere Fassungen nicht ungefragt löschen.
- Laufdaten des **Zielprojekts**: `.bts/runs/<id>/`, selbst ignoriert. Enthalten Plan-/Konfigurationssnapshots, Git-Baselines, Patches, Testlogs, Reviews und Ereignisse. Nicht einchecken oder ungefragt löschen.
- Zustandsänderungen nutzen POSIX-Dateisperren und atomische Dateiersetzung. Testkommandos/Zustandsübergänge sind serialisiert; die Implementierungsarbeit kann parallel stattfinden. Git-Snapshots verwenden einen temporären Index und schreiben Objekte, keine Commits; Nutzerindex und HEAD bleiben erhalten.
- Run-Status: `running`, `paused`, `blocked`, `needs_input`, `cancelled`, `completed`. Paketstatus: `pending`, `implementing`, `awaiting_review`, `changes_requested`, `accepted`, `integrated`. Wiederaufnahme prüft Verträge und Arbeitsstände; einen Blocker nicht bloß durch Statusänderung umgehen.
- Tokenzahlen und aufgelöste Modelle bleiben unbekannt, wenn der Host sie nicht meldet. Teilwerte registrierter Unteragenten enthalten nicht den Koordinator. Mehr Agenten/Reviews können mehr Tokens verbrauchen; keine unbelegte Ersparnis versprechen.

## Befehle, Tests und Abnahme

Aus dem tatsächlichen Quellcheckout ausführen:

```sh
python3 -m unittest discover -v
python3 scripts/bts.py --help
python3 scripts/build_release.py
python3 scripts/smoke_fixture.py
docker compose config --quiet
docker compose run --build --rm tests
```

`smoke_fixture.py` erzeugt nur ein isoliertes Drei-Paket-Testrepository mit synthetischem Ausgangscommit, startet keine Modelle und genehmigt keine Produktänderung. `bts.py` liefert JSON (`ok`, `data` beziehungsweise `error`) und passende Exitcodes. Befehlsgruppen: `config`, `plan`, `run`, `integration`, `package`, `review`, `agent`, `doctor`; `--repo` steht vor der Befehlsgruppe.

Verifiziert für 0.1.2: **12 Paket-/CLI-Tests auf macOS**, **58 Tests im neu gebauten Python-3.11-Compose-Container**, isolierte Installation des entpackten Archivs mit dem appgebündelten Codex und unveränderter persönlicher Konfiguration. Frühere 0.1.0-Gesamtsuite: 53 Tests auch unter macOS/Python 3.14.4. GitHub-Actions-Matrix: macOS/Linux und Python 3.11/3.14; aktuellen Remote-Status am jeweiligen Commit prüfen.

Gezielter nativer Modelltest am 29. November: persönliche Umsetzungsrolle `gpt-6-luna`/`high` wurde mit frischem Kontext gestartet, Hauptchat `gpt-6.1-sol`/`high`. Zugeordnete Host-Session-/`turn_context`-Metadaten bestätigen tatsächlich unterschiedliche Modellwerte und das angeforderte Effort; kein Schluss allein aus Spawn-Argument oder Worker-Selbstauskunft. Drei Red-/Green-Fälle, unabhängiger erneuter Green-Lauf und drei Modellschutztests bestanden. Kein kompletter BTS-Workflow-Test; Details in VALIDATION.md und lokal ignoriertem `dist/model-dispatch-check-2026-11-29.json`.

Nativer 0.1.0-Test: frischer Sol-Planer, zwei parallele Luna-Pakete, abhängiges drittes Luna-Paket, drei getrennte Sol-Paketreviews und frisches Sol-Gesamtreview; Integration und lokale Übernahme erfolgreich, HEAD/Index unverändert. Sol/Luna waren Testanforderungen, keine Nutzervorgaben; effektive Hostmodellnamen/Tokenverbrauch wurden nicht zusätzlich gemeldet. Eine unabhängige Simulation prüfte Gesamtreview-Korrektur, Invalidierung abhängiger Pakete und Erhalt unabhängiger Arbeit. Details: [VALIDATION.md](VALIDATION.md).

## Installation, Releases und bekannte Uploadfehler

- Lokale Installation über den appgebündelten Helfer aktualisieren: `better-token-saver@better-token-saver-local`; anschließend aktuelle Version und genau eine installierte/aktivierte BTS-Identität mit `plugin list` sowie installierte Skills/Referenzen gegen die Quelle prüfen. Sichtbares Planungs-/Dialogverhalten nach Neustart separat praktisch bestätigen. Abnahme 0.1.8: 60 Compose-Tests inklusive zwei Paketaktivierungs-Regressionen; ab 0.1.9 zusätzlich 14 gezielte Paket-/CLI-/Aktivierungsprüfungen und vier Skill-Strukturprüfungen. Die native Lebenszyklusprobe umfasst elf Turns/15 Entscheidungen mit synthetischen Lauf-/Dialogdaten; echte Desktop-Dialogpersistenz und tatsächliche Kontextkompaktierung sind nicht bestätigt. Kein Nachweis einer globalen Host-Agentensperre.

- Lokale Installation ab 0.1.5: **ein** zentral registrierter Repository-Marketplace `better-token-saver-local`, Quelle ursprünglicher Quellcheckout, Anzeigename **BTS Lokal (Entwicklung)**. Plugin-Anzeigename ab 0.1.6 wieder **Better Token Saver**, ID unverändert; die lokale Herkunft wird ausschließlich über den Marketplace gekennzeichnet. Registrierung mit dem App-Helfer `/Applications/ChatGPT.app/Contents/Resources/codex-cli/bin/codex plugin marketplace add <Quellcheckout>`. Der zusätzlich angelegte persönliche Marketplace `bts-personal-local` wurde entfernt; Sicherung `~/.agents/plugins/marketplace.bts-backup-20261129.json`. Keinen zweiten persönlichen Eintrag für dieselbe Quelle anlegen. `plugin list --available --json` zeigt innerhalb und außerhalb des Projekts genau eine BTS-Identität. Die vom Nutzer gelöschte frühere ZIP-Account-Version nicht erneut installieren. Host-Caches nicht manuell bearbeiten; Anzeige nach Neustart prüfen.

- Desktop: **Plugins → Hinzufügen → Plugin-Archiv hochladen**, aktuelle ZIP `dist/better-token-saver-0.1.20.zip` wählen. Danach neuer Chat und `$bts-configure`. Nutzer braucht keine separate CLI-Installation.
- Der Build erzeugt **genau ein** `.codex-plugin/plugin.json` direkt im Archivstamm, ohne äußeren Paketordner, zweiten Manifesttyp oder Marketplace-Katalog. Laufzeit, Skills, Referenzen und Dokumentation sind enthalten; Tests, Git-Historie, Caches und private lokale Dateien nicht.
- `plugin.json` bleibt die kanonische portable Quelldefinition. Der Build generiert daraus das einzelne Codex-Uploadmanifest. Der Repository-Marketplace bleibt für Git-/lokale Quellen im Checkout. Source-Version, Kompatibilitätsmanifest und `bts/__init__.py` konsistent halten.
- Pflichtfelder umfassen **`author.name` und `interface.developerName`**; beide derzeit `Better Token Saver`. `requires_local_executor: true` kennzeichnet die lokale Desktop-Laufzeit. Metadaten-Vorabprüfung vor dem Überschreiben eines Releases ausführen; sie ersetzt nicht den entfernten Uploadvalidator.
- 0.1.0: Nutzer-Upload meldete `Expected a single plugin archive`; der erfolgreiche CLI-Test hatte diesen Weg nicht abgedeckt. 0.1.1 beseitigte die Strukturmeldung, scheiterte danach am fehlenden `interface.developerName`. 0.1.2 ergänzt beide Herausgeberfelder und Build-Regressionen.
- Nutzer hat die erfolgreiche Desktop-Installation von **0.1.2** bestätigt. **0.1.3** korrigiert den Configure-Dialog: je Rolle zuerst Modell aus Hostkatalog/Spawn-Vertrag, danach Reasoning-Stufe, anschließend nächste Rolle; persönliche Einstellungen als Standard, keine Aktivierungsfrage; asynchrone Fragen bis zur Antwort offen halten oder persistente Chatfrage verwenden. Vor Antworten keine Speicherung/Erfolgsmeldung. Die neue Dialogführung braucht weiterhin einen tatsächlichen Desktop-Test. Desktop-Computer-Use-Zugriff auf Codex wurde durch die Tool-Sicherheitsgrenze verweigert; nicht umgehen.
- ZIP-Updates manuell am bestehenden Plugin über „Neue Version hochladen“, soweit angeboten; danach neuen Chat verwenden. Quelländerungen aktualisieren installierte Pakete nicht automatisch. Einstellungen liegen außerhalb des Pakets. GitHub-Quellcode allein erzeugt keine automatische Synchronisierung; die passende Marketplace-/Workspace-Quelle muss eingerichtet sein.
- `dist/` enthält ignorierte ZIPs und lokale Prüfberichte. Bereits erzeugte/installierte Archive ändern sich durch Dokumentationsänderungen nicht automatisch. Für ein neues Release neu bauen und prüfen; keine öffentliche Plugin-Veröffentlichung behaupten.

## Dienste und Deployment

BTS ist vom Nutzer ausdrücklich als **lokales Plugin** von Compose-/Deploy-Cockpit-Pflichten ausgenommen. Keine Serverdienste, Datenbank, Ports, Healthchecks, Servicevolumes oder Login-Proxy-Authentifizierung nötig. Compose enthält ausschließlich einen beendbaren Testdienst (`restart: "no"`, ohne Laufzeitnetzwerk); nach Tests den Abschlusszustand prüfen. `.env.example` enthält keine Geheimnisse.

Die Ausnahme gilt nicht für die von BTS bearbeiteten Anwendungen: deren Compose-, Cockpit-, Datenhaltungs-, Migrations- und Authentifizierungsverträge müssen in Planung/Tests berücksichtigt werden. Wenn eine Zielanwendung Authentifizierung benötigt, den vom Nutzer/Projekt benannten Login-Proxy-Integrationsvertrag **vollständig vor Planung und Umsetzung** lesen.
