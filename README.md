# Comet Tail 0.1.0

Experimentelle Windows-Anwendung für vorbereitete Messreihen von Koma und Schweif.
Dokumentation, Literatur und Beispiel in index.html. Das Programm bestimmt eine projizierte lineare Bewegung und eine Winkelrate. Es ermittelt keine gesicherte Kernrotation. Der Windwert dient einem Wegvergleich.

## Lokaler Build
Python 3.11 mit Tk, PyInstaller und Inno Setup 6 verwenden.
Mit python -m unittest testen, dann pyinstaller --noconfirm --clean CometTail.spec ausführen.
Vor einem Release zuerst die Anwendung signieren, dann iscc setup.iss ausführen und das Setup signieren.
Keine Rohdaten oder Binärpakete im Repository.

## FITS-Sektoren
Separates Python-Skript mit numpy, scipy, astropy und Pillow. Aufruf mit python sectors.py Eingabe Ausgabe x y. Ein Verzeichnis mit mindestens drei chronologisch benannten .fits-Dateien gleicher Geometrie, neues Ausgabeverzeichnis und ungefähres Zentrum in nullbasierten Pixeln angeben. Mindestens 330 Pixel Rand lassen. Die Suche folgt dem geglätteten Maximum im Bereich von ±80 Pixeln. Zentren, Sättigung und Sternüberlagerungen manuell prüfen. Winkel im Detektorsystem. Die PNG-Dateien zeigen Medianreste, keine kalibrierten Flüsse.

## Modellfunktionen in dynamics.py
wind_path integriert dv/dt = (u−v)/τ. Die Zielgeschwindigkeit u ergibt sich durch Projektion des relativen Sonnenwindvektors auf die Messachse. τ ist ein freier Parameter. Dies ist ein vereinfachtes Szenario, keine MHD-Simulation. Es werden keine externen Windwerte abgerufen.
spiral berechnet einen gleichförmig rotierenden Jet bei Blick entlang der Drehachse und konstanter Expansion. recurrence vergleicht Winkelprofile für vorgegebene Perioden und liefert die Zahl passender Paare sowie ihre mittlere Korrelation. Ein Maximum allein beweist keine Kernrotation. Diese Funktionen sind separat von der Windows-Oberfläche verwendbar.
