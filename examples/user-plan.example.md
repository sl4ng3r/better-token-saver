# Beispiel: fachlich vollständiger Nutzerplan

Dieses Beispiel zeigt die Darstellungsform für den isolierten Bestell-CSV-Test. Es ist kein neuer freigegebener Paketplan. Bei echten Aufträgen ergeben sich Inhalt und Länge aus den tatsächlich vereinbarten Anforderungen und allen späteren Antworten. Technische Umsetzungsschritte stehen im separaten Detailplan.

Ziel: Bestellzeilen verlässlich berechnen und ihre Daten unverändert als korrektes CSV ausgeben.

## Package 1 – Verlässliche Geldbeträge

- Mengen müssen ganze Zahlen von 0 bis einschließlich 1.000.000 sein. Wahrheitswerte und andere Eingabetypen gelten nicht als Mengen.
- Stückpreise werden als Text mit 1 bis 16 Zeichen angenommen: Ziffern und optional ein Punkt mit einer bis vier Nachkommastellen. Führende Nullen sind erlaubt. Leerzeichen, Vorzeichen, Exponenten und andere Ziffernschriften sind ungültig. Der Zahlenwert liegt zwischen 0 und einschließlich 1.000.000.
- Erst Menge mal Stückpreis rechnen, dann den Gesamtbetrag einmal kaufmännisch auf Cent runden. Beispiel: zweimal `1.005` ergibt `2.01`, nicht `2.02`.
- Die Rückgabe hat immer zwei Nachkommastellen mit Punkt: beispielsweise `0.00` bei Menge null oder `0.01` für einen Stückpreis von `0.005` bei Menge eins. Auch der größte erlaubte Gesamtbetrag wird vollständig ohne Exponent ausgegeben.
- Ungültige Eingaben werden mit dem vereinbarten Fehler `invalid order line` zurückgewiesen.
- Andere Rundungseinstellungen der aufrufenden Anwendung beeinflussen das Ergebnis nicht und bleiben unverändert, auch bei Fehlern.
- Die bestehenden öffentlichen Aufrufe bleiben erhalten; es werden keine neuen Bibliotheken oder Schnittstellen eingeführt.

Abnahme: konkrete Null-, Maximal-, Rundungs- und Fehlerfälle sowie unveränderte Aufrufereinstellungen prüfen. Dieses Paket ist Voraussetzung für Package 2.

## Package 2 – Korrekte CSV-Ausgabe

- Eine Liste von Bestellzeilen annehmen. Jede Zeile enthält mindestens Artikelkennung, Menge und Stückpreis. Zusätzliche Angaben werden ignoriert. Eine leere Artikelkennung ist erlaubt; die Kennung muss Text sein.
- Fehlende Pflichtangaben, eine falsche Listen-/Zeilenstruktur oder ein falscher Kennungstyp führen zu `invalid order row`. Die Struktur wird je Zeile vor Menge und Preis geprüft.
- Bei gültiger Zeilenstruktur die Berechnung und Eingabeprüfung aus Package 1 verwenden. Deren Fehler `invalid order line` wird unverändert weitergegeben.
- Die Ausgabe enthält genau die Spalten `sku,quantity,unit_price,total` in dieser Reihenfolge, mit dieser unquotierten Kopfzeile. Eine leere Liste liefert nur die Kopfzeile mit abschließendem Zeilenumbruch.
- Die Zeilenreihenfolge sowie die Artikelkennung und der ursprüngliche Preistext bleiben erhalten, einschließlich führender Nullen und angegebener Nachkommastellen.
- Datenfelder werden mit Anführungszeichen und standardkonformer CSV-Escapierung ausgegeben. Kommas, Anführungszeichen, Unicode und eingebettete Zeilenumbrüche einschließlich CR und CRLF bleiben als Daten erhalten. Die Datensatzenden verwenden LF; auch der letzte Datensatz endet damit.
- Der Gesamtbetrag stammt aus Package 1: Menge 2 und Preistext `1.005` ergeben beispielsweise die CSV-Werte `A`, `2`, `1.005`, `2.01` für Artikel `A`.
- Eingabelisten, Zeilen und zusätzliche verschachtelte Angaben bleiben bei Erfolg und Fehlern unverändert. Wiederholte Aufrufe liefern das gleiche Ergebnis beziehungsweise den gleichen Fehler.
- Eine ungültige spätere Zeile bricht den gesamten Aufruf mit dem entsprechenden Fehler ab. Es wird keine teilweise fertige CSV zurückgegeben und keine Datei geschrieben.
- Es handelt sich ausdrücklich um unveränderte Rohdaten: formelähnliche Artikelkennungen werden nicht verändert. Eine Absicherung für Tabellenkalkulationen, Streaming und zusätzliche Kommandozeilenfunktionen sind nicht Teil dieses Auftrags.

Abnahme: exakte Beispielausgaben, CSV-Rücklesen, Sonderzeichen, Fehlerpriorität, Preisübernahme und unveränderte Eingaben prüfen. Das Paket startet erst nach dem geprüften und integrierten Package 1.

Die Gesamtabnahme umfasst beide Pakete, die vorhandenen Kompatibilitätsprüfungen, unabhängige Reviews und den Testcontainer. Das Ergebnis sind lokale Änderungen; ein Produktivdeployment gehört nicht dazu.

An dieser Stelle steht bei einem echten Plan der verifizierte Link „Technischer Detailplan (plan.md)“ zur tatsächlich gespeicherten Datei. Ein Beispielpfad ist keine gespeicherte Plandatei und wird deshalb hier nicht verlinkt.
