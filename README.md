# Comet Tail 0.1.0

Experimentelle Windows-Anwendung für vorbereitete Messreihen von Koma und Schweif.
Dokumentation, Literatur und Beispiel in index.html. Das Programm bestimmt eine projizierte lineare Bewegung und eine Winkelrate. Es ermittelt keine gesicherte Kernrotation. Der Windwert dient einem Wegvergleich.

## Lokaler Build
Python 3.11 mit Tk, PyInstaller und Inno Setup 6 verwenden.
Mit python -m unittest testen, dann pyinstaller --noconfirm --clean CometTail.spec ausführen.
Vor einem Release zuerst die Anwendung signieren, dann iscc setup.iss ausführen und das Setup signieren.
Keine Rohdaten oder Binärpakete im Repository.
