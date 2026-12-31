from morph import *
from datetime import datetime
t=np.array([datetime.fromisoformat(x[0]).timestamp() for x in json.loads(Path('examples/swan18.json').read_bytes())['frames']])
m=json.loads(Path('examples/tracks.json').read_text(encoding='utf8'))['18']
a,b=np.array(m['axis'])
km=m['km']*3348/np.linalg.norm((b-a)*[960,472])
for source in ['movie','clean']:
 s=Path('morph.py').read_text(encoding='utf-8-sig').split(' out=[]')[0].replace('work/clean/',f'work/{source}/')
 exec(s+' return cube,ridge')
 c,r=analyze('18')
 for L in (28,35,42):
  v=[]
  for start in range(53,58):
   pts=[]
   for i in range(start,start+45,5):
    y,amp,_,_=r(c[i:i+5])
    z=gf(y-(np.roll(y,L)+np.roll(y,-L))/2,5)
    pts.append(225+np.argmax(z[225:321]))
   v.append(round(float(np.polyfit(t[start+2:start+45:5]-t[start+2],pts,1)[0]*km),1))
  print(source,L,v,flush=True)
