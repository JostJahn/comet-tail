# Comet Tail 0.12.0

Experimentelle Windows-Anwendung für vorbereitete Messreihen von Koma und Schweif.
Dokumentation, Literatur und Beispiel in index.html. Das Programm bestimmt eine projizierte lineare Bewegung und eine Winkelrate. Es ermittelt keine gesicherte Kernrotation. Der Windwert dient einem Wegvergleich.

## Arbeitsbereiche und Filme
Die Datumsreiter zeigen vorbereitete Beispiele. Eigene Bilder öffnet die aktuelle Dateiliste, Ergebnis ihre Messung. Serie schließen entfernt die eigene Serie aus der Sitzung. Die Originaldateien bleiben erhalten. Die Modelle verwenden die geladene Serie. Ein Beispiel lässt sich ohne erneuten Import entlang der aktuell gefitteten Geraden nachmessen.

WCS zeitlich wählt den über mehrere Aufnahmen am Sternhimmel registrierten Filter. Durchgezogen bedeutet gemessen, gestrichelt bedeutet interpoliert oder extrapoliert. Die Spurauswahl steuert die Lupe. Waagerecht, Isolieren und Stack erlauben die bewegungskorrigierte Betrachtung. Die Anzahl ist über Bilder einstellbar. Neu messen prüft den Korridor erneut auf lokale Merkmale. Die aktualisierte Gerade kann als nächste Vorgabe dienen. Vor dem Build mit python fetch_examples.py die Filme bereitstellen.

## Messpunkte bearbeiten
Wähle die Spur und aktiviere „Nur Messungen“. Ziehe eine Marke im Film oder einen runden Punkt im Diagramm. Umschalt+Klick setzt einen Punkt im Film, Rechtsklick entfernt ihn. Strg+Z nimmt die letzte Korrektur zurück. Strg+S speichert die aktive Serie mit den Korrekturen als .ctail-Projekt, Strg+L öffnet das Projekt. Originale bleiben separat.

## Beschleunigung
Die App vergleicht Gerade, Parabel und zwei zusammenhängende lineare Abschnitte. Beschleunigung und Blockfehler beziehen sich auf die Bildebene. Eine einzelne Spur auswählen, um alle Kurven zu sehen. Bei den 12 auswärts laufenden Kandidaten aus fünf SWAN-Nächten erfüllt keine Spur die Kriterien für eine robuste konstante Beschleunigung. Die Tabelle examples/Beschleunigung.csv enthält die Einzelresultate. Weitere Details in series_help.html.

## Lokaler Build
Python 3.11 mit Tk, PyInstaller und Inno Setup 6 verwenden.
NumPy für die App sowie Astropy für die FITS-Referenztests installieren. Mit python -m unittest testen, dann pyinstaller --noconfirm --clean CometTail.spec ausführen.
Vor einem Release zuerst die Anwendung signieren, dann iscc setup.iss ausführen und das Setup signieren.
Keine Rohdaten oder Binärpakete im Repository.

## FITS-Sektoren
Separates Python-Skript mit numpy, scipy, astropy und Pillow. Aufruf mit python sectors.py Eingabe Ausgabe x y. Ein Verzeichnis mit mindestens drei chronologisch benannten .fits-Dateien gleicher Geometrie, neues Ausgabeverzeichnis und ungefähres Zentrum in nullbasierten Pixeln angeben. Mindestens 330 Pixel Rand lassen. Die Suche folgt dem geglätteten Maximum im Bereich von ±80 Pixeln. Zentren, Sättigung und Sternüberlagerungen manuell prüfen. Winkel im Detektorsystem. Die PNG-Dateien zeigen Medianreste, keine kalibrierten Flüsse.

## Modellfunktionen in dynamics.py
wind_path integriert dv/dt = (u−v)/τ. Die Zielgeschwindigkeit u ergibt sich durch Projektion des relativen Sonnenwindvektors auf die Messachse. τ ist ein freier Parameter. Dies ist ein vereinfachtes Szenario, keine MHD-Simulation. Es werden keine externen Windwerte abgerufen.
spiral berechnet einen gleichförmig rotierenden Jet bei Blick entlang der Drehachse und konstanter Expansion. recurrence vergleicht Winkelprofile für vorgegebene Perioden und liefert die Zahl passender Paare sowie ihre mittlere Korrelation. Ein Maximum allein beweist keine Kernrotation. Diese Funktionen sind separat von der Windows-Oberfläche verwendbar.


## 0.2.0 · Messungen und Kontrollversuche
Die GUI enthält FITS-Import und CSV-Export, Dark- und Flat-Korrektur, Prüfung einer Periode an Ringprofilen, das Wind- und Spiralmodell sowie die Suche nach linearen Spuren im Schweif. Lokale Beispiele in examples zeigen die X09-Beobachtungen und zwei künstliche Vergleichsdaten. Die Messung erfolgt in Bildkoordinaten, die Kameraorientierung muss während einer Serie konstant bleiben. Der Suchwinkel läuft von rechts zur steigenden Zeilennummer. Die Zeit bezieht sich auf DATE-OBS plus halbe Belichtung. Die Programme führen keine automatische Astrometrie durch.
Bei der manuellen Auswahl keine gestackten Kopien derselben Aufnahme verwenden. Die GUI lädt unkomprimierte primäre FITS-Bilder mit zwei Achsen. Spurwerte sind heuristische Diagnosen. Unbestätigte Testgeschwindigkeiten dürfen nicht als Gas- oder Windgeschwindigkeiten interpretiert werden.

## 0.3.0 · Zeitraffer
Vor dem ersten Build mit einem frischen Checkout einmal explizit python fetch_examples.py ausführen. Die zehn großen Zeitreihen liegen getrennt vom Quellcode auf der Produktwebsite. Der Abruf prüft die veröffentlichten Dateien gegen movies.sha256.json. Das Setup enthält alle Aufnahmen. Die installierte GUI arbeitet offline. Für eine portable Ausführung aus dem PyInstaller-Ordner zusätzlich die zehn examples/swan*.json und examples/clear*.json nach _internal/examples kopieren.

Die Wiedergabe entspricht der Reihenfolge der 519 Belichtungsmitten. Abstände zwischen Aufnahmen können variieren. Die Helligkeitsskala wird je Bild angepasst, und das Fenster folgt dem Kometenkopf in ganzen Pixeln. Es gibt keine Schärfung, Differenzbildung oder Stapelung im Film. Kandidaten sind separat gezeichnete Messpunkte der Testspur, die in diesem Bild den lokalen Schwellenwert und die seitlichen Kontrollen bestehen. Kein Treffer beweist für sich einen Knoten. Mit M schaltet man die Ringe um, mit K springt man zum nächsten Treffer und mit den Pfeiltasten wechselt man einzelne Bilder.

## 0.4.0 · Vergleich mit Sternmaske

S wechselt zwischen Original und sternreduzierter Ansicht derselben Aufnahme. Das Weg-Zeit-Diagramm folgt der aktuellen Bildnummer. Ein Klick zeigt die entsprechende Aufnahme und ein Fadenkreuz auf der Messachse. Bei den Serien vom 18. und 21. September zeigt „Spur vergrößern“ nur die Umgebung der kurzen Prüfspur. Die Wiedergabe wiederholt diesen Abschnitt. Das Original zeigt die früheren Einzelbildtreffer, die sternreduzierte Variante die neu vermessenen Maxima. Die gefüllten Lücken im Anzeigebild werden bei der Messung ausgeschlossen. Ein Geschwindigkeitswert beschreibt die angepasste Bewegung in der Bildebene. Die Zuordnung zu einem Knoten ist offen.

Die Auswertung benötigt lokale, nicht mitgelieferte FITS-Streifen und Bildausschnitte. Sie läuft außerhalb der Anwendung. clean_movies.py erzeugt die Masken, track_swan.py und controls.py berechnen die Spur- und Kontrollwerte, charts.py und focus6.py erstellen die Übersichten und Detailansichten. Die Reihenfolge für die Erzeugung ist wichtig. Die Windows-Anwendung öffnet die fertigen Beispiele unabhängig vom Archiv. Die Suche für frei geladene FITS-Serien verwendet weiterhin das ursprüngliche Verfahren.

## Einzelbildvergleich 0.7.0

Die fünf SWAN-Tabs zeigen den Abstand im Verlauf der Zeit. Jede Zeile wählt eine Spur aus. Die CSV enthält alle 31 Spuren. Negative Steigungen bedeuten eine Bewegung zum Kern. SE bezeichnet den formalen Standardfehler der linearen Regression. Die beiden Schätzungen beruhen auf denselben Aufnahmen und sind statistisch abhängig.

Zur Neuberechnung benötigt compare.py die Einzelpositionen in examples/singles.json, die Gruppen in examples/features.json, die mit fetch_examples.py geladenen Filme und work/geo8.txt aus geo8.py. Die Entfernungen und Phasenwinkel werden stündlich interpoliert. Die beiden axialen Spalten setzen Bewegung entlang der Sonnengegenrichtung voraus. Die frühere Gruppensteigung bleibt erhalten, ihr Achsenabschnitt wird aus den gerundeten Gruppenpunkten rekonstruiert. Durch die Auswahl nahe der Gruppenspur ist die Einzelbildgeschwindigkeit keine unabhängige Bestätigung.

## Windows 0.8.0

Die Standardansicht in dashboard.py verbindet sechs Teilfenster. Doppelklick und Escape wechseln die Größe. Strg und Umschalt markieren mehrere Zeilen. Alle und Einzel wechseln den Auswahlumfang. Auf der Webseite teilen sich Vergleich und Zeitraffer die Auswahl über fitselect und filmselect.

astrometry.py prüft das WCS mit Astropy und führt ASTAP ausschließlich mit einer temporären Kopie aus. Für FITS mit Brennweite und Pixelgröße wird die Bildhöhe berechnet. Für andere Aufnahmen einschließlich JPEG sucht ASTAP automatisch. Für die WCS-Lösung werden ein passender Sternkatalog und ein hinreichend sternreiches Bild benötigt. Ein Bild ohne Lösung bleibt zur Ansicht verfügbar. Arbeitskopien für eine spätere Verwendung vor Programmende als FITS speichern. Die Formmessungen im Archiv werden nicht auf eigene Bilder übertragen.

Zum Bauen Python 3.11, NumPy, Pillow, Astropy, PyInstaller und Inno Setup verwenden. Die Daten der fünf Nächte vorab mit fetch_examples.py laden. Die Tests test_model.py und test_science.py betreffen die numerischen Routinen.

## Serienanalyse 0.9.0

series.py misst aus Bilddaten und geprüften WCS-Lösungen die Koma, die Schweifachse und Kandidaten entlang der Helligkeitslinie. Die Oberfläche in series_ui.py verwendet dieselben sechs Ansichten für geladene Serien und die festen SWAN-Beispiele. Der Import verarbeitet die Aufnahmen in einem Hintergrundthread. Resultate und Bildstreifen liegen im temporären Verzeichnis der App. Die CSV sichert Einzelmessungen und die beiden Geschwindigkeitsfits. Die Winkelrate ist in Bogensekunden pro Minute angegeben, wenn keine Distanz vorliegt. Eine Zeitvorgabe überschreibt vorhandene Zeitstempel in der Reihenfolge des Imports. Hinweise zu Auswahlgrenzen und Netzwerkabfragen stehen in series_help.html.

### ASTAP-Koordination

Der von VdS Summenbild übernommene Starter astap_windows.py serialisiert Aufrufe über den gemeinsamen Mutex Global\Codex.ASTAP.Solver.v1. Erst nach Zuweisung zum Windows-Job mit höchstens zwei CPUs wird der Prozess fortgesetzt. Die Jobverwaltung benötigt pywin32. Die Tests in guard13.py verwenden einen eigenen Test-Mutex und Ersatzprozesse. Erfolgreiche WCS-Header werden anhand des Datei-Hashes im lokalen Anwendungsprofil gespeichert. Die Klassifikation unbestimmter Bildtypen wird pro Import abgefragt. Für Bilder mit Startkoordinaten gilt zuerst der 1°-Radius, danach nötigenfalls die blinde Suche.
