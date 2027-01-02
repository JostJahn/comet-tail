from pathlib import Path
import numpy as np
from acceleration import diagnostics
t=np.arange(80)*25.;rng=np.random.default_rng(16)
for a in [0,.025,-.025]:
 y=30000+55*t+.5*a*t**2+rng.normal(0,200,len(t))
 d=diagnostics(np.stack([t,y],1),False,.2,9)
 print(d['acc'],d['err'],d['reason'])
 assert abs(d['acc']-1000*a)<1 and d['hint']==bool(a)
 assert not diagnostics(np.stack([t,y],1),False,.8,9)['hint']
 assert not diagnostics(np.stack([t,y],1),False,.2,3)['hint']
y=30000+20*t+50*np.maximum(t-1000,0)
d=diagnostics(np.stack([t,y],1),False,.1,10)
assert abs(d['split']-1000)<1 and abs(d['v1']-20)<.001 and abs(d['v2']-70)<.001 and not d['hint']
print('OK')
