from pathlib import Path
import numpy as np,json
from datetime import datetime
root=Path('examples')
features=json.loads((root/'features.json').read_text())
raw=json.loads((root/'singles.json').read_text())
out={}
for tag,m in features.items():
 if not m['tracks']:continue
 t=np.array([datetime.fromisoformat(r[0]).timestamp() for r in json.loads((root/f'swan{tag}.json').read_bytes())['frames']])
 t=(t-t[0])/np.median(np.diff(t))
 for f in m['tracks']:
  key=f['id'];points=f['pts'];hits=raw[key]
  times=[np.mean(t[a-1:b]) for a,b,*_ in points]
  frame=np.arange(points[0][0]-1,points[-1][1])
  def estimate(i):
   samples=[(t[int(j)-1],v,1) for j,v in hits.items()]
   samples += [(x,p[2:],1.5) for x,p in zip(times,points)]
   dt=np.array([q[0]-t[i] for q in samples])
   w=np.exp(-.5*(dt/3)**2)*np.array([q[2] for q in samples])
   fit=np.linalg.lstsq(np.stack([np.ones_like(dt),dt],axis=1)*w[:,None]**.5,np.array([q[1] for q in samples])*w[:,None]**.5,rcond=None)[0][0]
   return [i+1,i+1,*np.round(fit,7)]
  out[key]={'smooth':[estimate(int(i)) for i in frame],'actual':[[int(i),int(i),*p] for i,p in hits.items()]}
  print(key,len(hits),len(frame),flush=True)
(root/'motion.json').write_text(json.dumps(out,separators=(',',':')))
