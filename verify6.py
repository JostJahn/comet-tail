from pathlib import Path
import numpy as np, json,base64,io
from PIL import Image
from datetime import datetime
from track_swan import best,peaks
t=np.arange(20)*24.
p=np.zeros((20,1117))
p[np.arange(20),100+np.arange(20)*2]=3.
test=best(p,t,240)
assert abs(test['speed']-60)<.01 and not best(p,t,240,-1)['pts']
assert not best(np.zeros_like(p),t,240)['pts']
x=np.zeros_like(p);x[:,30:41]=np.arange(11,0,-1)
assert not peaks(x,x*0,x*0).any()
m=json.loads(Path('examples/tracks.json').read_text(encoding='utf8'))
for tag,a in m.items():
 raw=json.loads(Path('examples/swan'+tag+'.json').read_bytes())
 clean=json.loads(Path('examples/clear'+tag+'.json').read_bytes())
 pairs=dict(a['pts'])
 assert len(raw['frames'])==len(clean['frames'])==a['total']
 times=[]
 loc=[]
 for i,(r,c) in enumerate(zip(raw['frames'],clean['frames'])):
    assert r[0]==c[0] and r[2]!=c[2]
    assert bool(c[1])==(i in pairs)
    with Image.open(io.BytesIO(base64.b64decode(c[2]))) as png:
        png.load()
        assert png.size==(raw['width'],raw['height'])
    if c[1]:
        assert c[1][2]==100+3*pairs[i] and all(0<u<1 for u in c[1][:2])
        times.append(datetime.fromisoformat(c[0]))
        loc.append(c[1][2])
 if loc:
    v=np.polyfit([(u-times[0]).total_seconds() for u in times],loc,1)[0]*a['km']
    assert abs(v-a['speed'])<.001
 print('verified',tag,a['total'],len(loc),flush=True)
Path('work/movies6-tested.txt').write_text('519 checked, including timestamps and refitted speeds')
