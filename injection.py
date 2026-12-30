import numpy as np
from knots import search
def synthetic(moving):
    rng=np.random.default_rng(42)
    a=rng.normal(size=(60,71,370)).astype('f')
    t=np.arange(60)*10
    if moving:
        for i in range(len(t)):
            a[i,29:42]+=6*np.exp(-.5*((np.arange(370)-50-i*2)/4)**2)
    return search(a,t,100)
if __name__=='__main__':
    for moving in [True,False]:
        m,a=synthetic(moving)
        print(m)
        assert m['strong']==moving
        if moving:assert abs(m['speed']-60)<3
