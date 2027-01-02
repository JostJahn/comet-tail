from pathlib import Path
import json,re,base64
def updated(s):
 d=Path('examples')
 data=lambda key:json.loads((d/(key+'.json')).read_bytes())
 feat=data('features')
 for key,name in [('motion','motion'),('night','features'),('widths','widths')]:
    start=s.index('const '+key+'=')+len(key)+7
    _,length=json.JSONDecoder().raw_decode(s[start:])
    s=s[:start]+json.dumps(data(name),separators=(',',':'))+s[start+length:]
 start=s.index('rows=[["12V1"')+5
 _,n=json.JSONDecoder().raw_decode(s[start:])
 rows=[[a['id'],str(a['pts'][0][0])+'–'+str(a['pts'][-1][1]),len(a['pts']),round(a['v'],1),None,round(a['rad'],1)] for night in feat.values() for a in night['tracks']]
 s=s[:start]+json.dumps(rows)+s[start+n:]
 s=s.replace('i<2?row[i]:row[i].toLocaleString','row[i]==null?"–":i<2?row[i]:row[i].toLocaleString')
 s=re.sub(r'(download="Strukturen.csv" href="data:text/csv;base64,)[^"]+',lambda m:m[1]+base64.b64encode((d/'Strukturen.csv').read_bytes()).decode(),s)
 lines=s.splitlines()
 lines[0]='<h2>Gruppenmessungen und Zeitraffer</h2>'
 lines[1]=f'<p>{len(rows)} mögliche Spuren in fünf Nächten. K+ und K− bezeichnen entgegengesetzte Biegungen, V eine örtliche Aufhellung. Negative Geschwindigkeiten stehen für Bewegung zum Kopf hin.</p>'
 lines[3]='<p>Die neue Suche verwendet das Rohprofil als Ortskontrolle. Es gibt keinen gesonderten Geschwindigkeitsfit im Rohfilm. „Orig.“ bleibt deshalb leer. Die Filme dienen der Ansicht. Die Berechnung verwendet die FITS-Daten.</p>'
 lines[4]='<p>N zählt Bildgruppen. Radial setzt Bewegung entlang der Sonnengegenrichtung voraus. Alle Geschwindigkeiten in km/s.</p>'
 lines[64]=''
 lines[65]=lines[65].replace('Für 18K+1 ergibt das 54,8 km/s.','')
 lines[68]='<p>Mindestens vier Gruppen, mindestens 75 % Belegung und die Prüfung auf ortsfeste Sterne begrenzen Fehlzuordnungen. Sternreste und scheinbare Bewegungen sind weiterhin möglich.</p>'
 lines[72]='<p>≈ steht für lokal geglättete Markierungen. Lücken sind im Modus „Nur Messungen“ sichtbar. Die ältere Bilddiagnostik unter dem Film dokumentiert zusätzliche Prüfungen unabhängig von den neuen Formspuren.</p></section>'+lines[72].split('</section>')[-1]
 return '\n'.join(lines)
