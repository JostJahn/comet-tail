from pathlib import Path
import base64

def comparison():
    table=Path('table.js').read_text(encoding='utf-8-sig')
    for key in ('series','options','settings','copy'):
        table=table.replace('#'+key,'#fit'+key)
    table=table.replace('comet.swan.columns','comet.fit.columns').replace('dir*(a[sort]-b[sort])',"a[sort]==null?(b[sort]==null?0:1):b[sort]==null?-1:dir*(sort?a[sort]-b[sort]:a[0].localeCompare(b[0],'de',{numeric:true}))")
    table=table.replace("}else cell.textContent=i===0?row[i]+'.':row[i].toLocaleString('de-DE',{minimumFractionDigits:i>=3?2:0});","""}else {
      cell.textContent=i<2?row[i]:fmt(row[i]);
      tr.onclick=e=>{const k=row[0];choose(e.ctrlKey&&!selection.includes(k)?[...selection,k]:[k])};
      if(!i)cell.style.textAlign='left';
    }""")
    table=table.replace('visible:true,wrap:true','visible:innerWidth>=720||[0,1,2,4,6].includes(i),wrap:true').replace("'comet.fit.columns.v1'","(innerWidth<720?'comet.fit.small.v2':'comet.fit.large.v2')")
    js=Path('comparison.js').read_text(encoding='utf8').replace('DATA_HERE',Path('examples/comparison.json').read_text(encoding='utf8')).replace('TABLE_HERE',table)
    csv=base64.b64encode(Path('examples/Vergleich.csv').read_bytes()).decode()
    return """<section id="fits"><h2>SWAN · Weg und Zeit</h2>
<div id="nightTabs" role="tablist" aria-label="Beobachtungsnacht"></div>
<h3 id="fitDate"></h3><div id="fitData">
<label>Form auswählen <select id="trackPick"></select></label> <button id="fitAll">Alle Strukturen</button> <button id="fitOne">Einzeln</button>
<div id="trackChecks" style="display:flex;flex-wrap:wrap;gap:6px 12px;margin:12px 0"></div>
<p>Mehrere Spuren anhaken oder mit Strg in der Tabelle wählen. Bei Mehrfachauswahl gilt die Farbe der jeweiligen Spur für beide Geraden. Die Auswahl gilt auch im Zeitraffer. Dort erscheinen Marken nur im zugehörigen Bildintervall.</p>
<p id="fitText" aria-live="polite"></p>
<svg id="distancePlot" style="width:100%;display:block;fill:white;font:13px Segoe UI,sans-serif" role="img" aria-label="Zeit nach rechts, Abstand nach oben"></svg>
<p><strong style="color:#52ebdc">● Einzelbilder · durchgezogen</strong> &nbsp; <strong style="color:#ffd36a">□ Bildgruppen · gestrichelt</strong></p>
<p>Bei einer einzelnen Spur zeigt die hellblaue Kurve die Parabel. Die rosa Linie zeigt zwei verbundene Geraden. Der Wechselzeitpunkt wird ab Serienbeginn gezählt. Die Zeit läuft nach rechts. Je höher ein Punkt liegt, desto weiter ist die Form vom Kern entfernt. Steigt die Gerade nach rechts, wandert sie nach außen. Ein Anstieg um 32.400 km in zehn Minuten entspricht 54 km/s. Die Achsen passen sich der Spur an. Vergleiche deshalb die Zahlenwerte.</p>
<h3>Geschwindigkeiten in km/s</h3><p><a download="Beschleunigung.csv" href="data:text/csv;base64,"""+base64.b64encode(Path('examples/Beschleunigung.csv').read_bytes()).decode()+"""">Alle Beschleunigungen, Fehler, Qualitätswerte und Abschnittsfits als CSV</a></p>
<p>Zeile anklicken, um die Spur zu zeigen. Δ v ist Einzel minus Gruppe. SE gibt den formalen Standardfehler der Steigung an. K bezeichnet einen Knick, V eine Verdichtung.</p>
<details id="fitsettings"><summary>Spalten und Breiten</summary><div id="fitoptions"></div></details>
<table id="fitseries" aria-label="Geschwindigkeiten in km/s"></table><button id="fitcopy">Tabelle kopieren</button></div>
<p><a download="Vergleich.csv" href="data:text/csv;base64,"""+csv+"""">Alle 31 Spuren als CSV</a></p>
<p>Bei 29 Spuren ist ein Vergleich möglich. Die absolute Differenz beträgt im Median 4,01 km/s. 18K+1 stimmt bis auf 0,38 km/s überein. Bei 21K−6 liefern zwölf Einzelbilder 21,74 statt 62,90 km/s. Diese Geschwindigkeit hängt stark von der Messmethode ab. Bei 21V1 und 21K−4 fehlen passende Einzelbilder.</p>
<details><summary>Wie entstehen Punkte und Geraden?</summary>
<p>Für jede Belichtung rechnen wir die ungeglättete Position mit dem zeitlich interpolierten Abstand aus JPL Horizons in Kilometer um. Eine Gerade nach kleinsten Quadraten gewichtet jeden Treffer gleich. Lücken bleiben leer. Die Gruppengerade verwendet die Zeitmittel der jeweiligen Bildgruppen. Die Einzelbildsuche ist an die Gruppenspur gebunden. Die Werte sind deshalb voneinander abhängig. Der Standardfehler erfasst weder diese Auswahl noch Sternreste oder falsche Zuordnungen.</p>
<p>Axial bedeutet Geschwindigkeit in der Bildebene geteilt durch den Sinus des Phasenwinkels zur mittleren Messzeit. Das setzt Bewegung entlang der Sonnengegenrichtung voraus. Die Werte beschreiben Formen im Schweif. Eine Teilchen- oder Sonnenwindgeschwindigkeit ist damit nicht direkt gemessen.</p></details></section><script>document.addEventListener('DOMContentLoaded',()=>{"""+js+"""})</script>"""
