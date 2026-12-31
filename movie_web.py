from pathlib import Path
import json,shutil,hashlib,base64
TAGS=('12','18','20','21','28')

def shell(tag,f):
    mb=Path('examples',f'swan{tag}.json').stat().st_size/1e6
    m=json.loads(Path('examples/tracks.json').read_text(encoding='utf8'))[tag]
    def png(key):return 'data:image/png;base64,'+base64.b64encode(Path(f'examples/{key}{tag}.png').read_bytes()).decode()
    def checks():
        x=m['checks']
        w=x['wide']
        wide=(f"Bei einer um zwei Anzeigepixel erweiterten Maske liegt die beste Spur in den Bildern {w['pts'][0][0]+1}–{w['pts'][-1][0]+1} bei {w['speed']:.1f} km/s.".replace('.',',',1) if w['pts'] else 'Mit erweiterter Maske bleibt keine auswärts gerichtete Spur übrig.')
        return f"Im Messstreifen wurden {str(m['masked']).replace('.',',')} % der Proben maskiert. "+wide+" Auch außerhalb des Schweifs können Helligkeitsschwankungen eine Spur vortäuschen."
    detail='<button class="focus-track" disabled>Spur vergrößern</button>' if m['pts'] else ''
    extra=''
    if tag=='18':
        extra='<button class="bend">Knick ab Bild 56</button><label><input class="shapes" type="checkbox" checked> Formen markieren</label>'
    extra+='<label>Formspur <select class="formpick"><option>Alle</option></select></label><span class="formstat"></span>'
    attrs=' '.join(f'data-{key}="{png(key)}"' for key in ['plot-swan','plot-clear']+(['detail-clear','detail-swan'] if detail else []))
    return f"""
<h3>Zeitraffer · {f['total']} Einzelaufnahmen</h3>
<div class="movie" tabindex="0" aria-label="SWAN am {tag}. September" data-day="{tag}" data-count="{f['total']}" data-size="{round(mb*1e6)}">
<div class="movie-controls"><label><input class="clean" type="checkbox"> Sterne reduzieren</label>{detail}
<span class="mode-name">Original mit Sternen</span></div>
<div class="movie-info"><span class="movie-stamp">Vorschau · Bild {f['n']}</span><span class="movie-load">Laden beim Start · {mb:.1f} MB</span></div>
<div class="movie-controls"><label><input type="checkbox" class="lens"> Bildlupe 4×</label><label title="Geschätzter Hintergrund, keine Kalibration mit Flats"><input type="checkbox" class="sky"> Vignettierung ausgleichen</label>{extra}</div>
<div class="movie-stage"><div class="inner"></div><span class="bendmark" hidden>Knick</span><span class="cloudmark" hidden>Aufhellung?</span><span class="reticle" hidden></span><span hidden class="movie-ring"></span></div>
<input class="movie-seek" aria-label="Bildnummer" type="range" min="1" max="{f['total']}" value="{f['n']}" step="1" disabled>
<div class="movie-controls">
<button class="play">Zeitraffer starten</button>
<button class="prev" disabled>Zurück</button><button class="next" disabled>Weiter</button>
<label><select class="fps" aria-label="Bilder pro Sekunde"><option>1</option><option>2</option><option selected>5</option><option>10</option><option>15</option></select> Bilder/s</label>
<button class="movie-zoom">Vollbild</button>
</div>
<div class="movie-controls">
<label><input class="mark" type="checkbox"> Alttreffer zeigen</label>
<button class="jump" disabled>Nächster Treffer</button></div>
<div class="movie-info"><span class="movie-state">Gelbe Ringe kennzeichnen einzelne Treffer, keine bestätigte Bahn.</span></div>
<div class="readout"><strong>Weg-Zeit-Diagramm</strong> · <span class="extent">Bild 1 bis {f['total']}</span></div>
<div class="ruler">Abstand vom Kometenkopf in Pixeln →</div>
<div class="ticks"></div>
<div class="strip" data-axis='{json.dumps(m["axis"])}' data-focus='{json.dumps(m.get("focus"))}' {attrs}>
<img alt="Helligkeitsprofil je Foto, erste Aufnahme oben, letzte unten" src="{png('plot-swan')}">
<div class="dotlayer"></div><span class="timebar"></span><span class="placebar" hidden></span></div>
<div class="probe">Zeit ↓ · Klicke ins Diagramm, um dieselbe Stelle im Foto zu sehen.</div>
<p class="mode-help">Die gelben Kreise zeigen einzelne Treffer der früheren Testgeraden.</p>
</div>
<p class="key">Der Ausschnitt folgt dem Kopf. Ein Häkchen bei „Sterne reduzieren“ wechselt zum selben Bild mit weniger Sternen, geglättet und im Kontrast verstärkt. Das Original ist nur für die Anzeige verkleinert und in der Helligkeit angepasst. Die tatsächliche Aufnahmezeit steht über dem Foto.</p>
<h3>Was bleibt nach der Sternmaskierung übrig?</h3>
<p><strong>{m['description']}</strong></p><p>{checks()}</p>
"""

def stage(w):
    # JSON lines keep the response readable incrementally even on slow links.
    checks={}
    names=[]
    for key in ('swan','clear'):
      for tag in TAGS:
        name=f'{key}{tag}.json'
        src=Path('examples')/name
        dst=w/name
        if not dst.exists() or dst.stat().st_mtime < src.stat().st_mtime:
            obj=json.loads(src.read_bytes())
            assert len(obj['frames'])==json.loads(Path('examples/frames.json').read_bytes())[tag]['total']
            with dst.open('w',encoding='ascii',newline='\n') as stream:
                stream.write('{"width":%d,"height":%d,"frames":[\n'%(obj['width'],obj['height']))
                for j,frame in enumerate(obj['frames']):
                    stream.write(json.dumps(frame,separators=(',',':'))+(',' if j+1<len(obj['frames']) else '')+'\n')
                stream.write(']}\n')
        checks[name]=hashlib.sha256(dst.read_bytes()).hexdigest()
        names.append(name)
    Path('movies.sha256.json').write_text(json.dumps(checks,indent=2),encoding='utf8')
    return names

def offline(out):
    folder=out/'Zeitraffer'
    folder.mkdir(exist_ok=True)
    for key in ('swan','clear'):
      for tag in TAGS:
        dst=folder/f'{key}{tag}.js'
        src=Path('website')/f'{key}{tag}.json'
        if not dst.exists() or dst.stat().st_mtime<src.stat().st_mtime:
            with dst.open('wb') as stream,src.open('rb') as raw:
                stream.write(f'window.{key}{tag}='.encode('ascii'))
                shutil.copyfileobj(raw,stream)
                stream.write(b';\n')
