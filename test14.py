import series as s,numpy as np
from PIL import Image
rng=np.random.default_rng(42)
y,x=np.ogrid[-218:218,:3420];x=x/4-.5;y=y/4
for signal in [False,True]:
 samples={k:[] for k in ['K+','V']}
 for i in range(7):
    z=x-200-i*6
    bend=9*np.exp(-.5*(z/13)**2) if signal else 0
    peak=1.5*np.exp(-.5*((z-230)/12)**2) if signal else 0
    beam=(1.1+peak)*np.exp(-.5*((y-bend)/6)**2)
    a=beam+rng.normal(0,1,beam.shape)
    for j in range(15):
        u=(j*181-i*2)%3400
        a[(j*89)%420:(j*89)%420+5,u:u+5]+=120
    pair,mask=s.native_band(Image.fromarray(a.astype('f')),np.array([2.,218.]),np.array([1.,0.]),3420)
    for k in samples:samples[k].append(s.matched([s.profile(p,True) for p in pair],k,mask[30:79].mean(0)>.55,True))
 for k,ps in samples.items():
    fits=list(s.paths(ps,np.arange(7)))
    print(signal,k,[(len(g),s.fit([(i,x) for i,x,y in g])[0]) for g in fits])
    if not signal:assert not fits
    else:assert any(abs(s.fit([(i,x) for i,x,y in g])[0]-6)<1 for g in fits)
