from pathlib import Path
from PIL import Image
import numpy as np,json
out=Path('examples')
def de(x):return f'{x:.1f}'.replace('.',',')
def details(m):
    if not m['pts']:return 'Keine zusammenhängende Folge nach der Sternmaskierung. Eine Geschwindigkeit lässt sich hier nicht bestimmen.'
    i,j=m['pts'][0]
    k,l=m['pts'][-1]
    dx=3*(l-j)
    message=(f"Bilder {i+1}–{k+1} · {len(m['pts'])} von {m['span']} Bildern mit Maximum. "
      f"Von {100+3*j} auf {100+3*l} Pixel in {de(m['duration'])} s. "
      f"Geradenanpassung an die Maxima ergibt {de(m['speed'])} ± {de(m['err'])} km/s in der Bildebene. "
      f"Bei {m['shuffle']} von 99 Zeitmischungen fand sich eine mindestens ebenso starke Spur. "
      f"Die Gegenrichtung ist {'stärker oder gleich stark' if m['reverse']>=m['score'] else 'schwächer'}. Kein gesicherter Knoten.")
    return message
if __name__=='__main__':
    data={}
    for tag in ('12','18','20','21','28'):
        m=json.loads(Path(f'work/track{tag}.json').read_text())
        m['description']=details(m)
        data[tag]=m
        for mode,src in [('clear','clear'),('swan','val')]:
            z=np.load(f'work/{src}{tag}.npy')
            assert z.shape==(m['total'],1117)
            # Same contrast range for both diagrams, blue represents missing measurements.
            g=np.clip(np.nan_to_num(z)*34+96,0,255).astype('uint8')
            a=np.repeat(g[...,None],3,axis=-1)
            a[~np.isfinite(z)]=[20,53,79]
            Image.fromarray(a).resize((576,144),Image.Resampling.NEAREST).save(out/f'plot-{mode}{tag}.png')
    (out/'tracks.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
    for day,m in data.items():print(day,m['description'])
