"""Track moving intensity enhancements in a comet-centred strip."""
import numpy as np

def smooth(a,n):
    k=np.ones(n)/n
    return np.array([np.convolve(np.pad(r,(n//2,n//2),mode='edge'),k,'valid') for r in a])

def sample(a,x,y,angle,length):
    v,s=np.mgrid[-105:106:3,100:length:3]
    t=np.deg2rad(angle)
    xx=np.rint(x+s*np.cos(t)-v*np.sin(t)).astype(int)
    yy=np.rint(y+s*np.sin(t)+v*np.cos(t)).astype(int)
    if xx.min()<0 or xx.max()>=a.shape[1] or yy.min()<0 or yy.max()>=a.shape[0]:
        raise ValueError('Schweifstreifen außerhalb des Bildes. Länge verkürzen.')
    return a[yy,xx]

def profiles(cube):
    # Median across a 39-pixel strip limits the influence of isolated stars.
    c=cube.shape[1]//2
    core=np.median(cube[:,c-6:c+7],axis=1)
    left=np.median(cube[:,c-33:c-20],axis=1)
    right=np.median(cube[:,c+20:c+33],axis=1)
    def residual(a):
        b=smooth(a,9)-smooth(a,41)
        b-=np.median(b,axis=0)
        noise=np.median(abs(b),axis=1,keepdims=True)*1.4826
        return np.clip(b/np.maximum(noise,1e-6),-6,6)
    return residual(core-(left+right)/2),residual(left),residual(right)

def search(cube,times,km):
    if len(times)<12 or cube.shape[2]<110 or km<=0 or not np.isfinite(km):
        raise ValueError('Mindestens 12 Bilder, 430 Pixel Länge und positive km/Pixel erforderlich')
    t=np.asarray(times,dtype=float)
    if np.any(np.diff(t)<=0) or not np.isfinite(cube).all():raise ValueError('Zeiten oder Bildwerte ungültig')
    a,l,r=profiles(cube)
    best=None
    # Scan tracks on both sides of zero to expose field-star contamination.
    for sign in [1,-1]:
        winner=None
        for shift in range(10,min(300,a.shape[1]-50),2):
            di=np.rint((t-t[0])/(t[-1]-t[0])*shift*sign).astype(int)
            start=np.arange(21-di.min(),a.shape[1]-21-di.max())
            if not len(start):continue
            ix=(np.arange(len(t))[:,None],start+di[:,None])
            val=a[ix]
            flank=np.maximum(abs(l[ix]),abs(r[ix]))
            good=(val>=2.5)&(flank<2.5)
            score=np.mean(np.clip(val,-3,3)-.35*flank,axis=0)
            j=int(score.argmax())
            if winner is None or score[j]>winner[0]:
                winner=(float(score[j]),int(good[:,j].sum()),int(start[j]),shift*sign,
                        [float(v.mean()) for v in np.array_split(good[:,j],3)])
        if sign>0:best=winner
        else:control=winner
    score,n,x,d,support=best
    strong=min(support)>=.4 and n>=.5*len(t) and score>control[0] and score>=1.5
    return dict(start=100+3*x,end=100+3*(x+d),seconds=float(t[-1]-t[0]),support=n,total=len(t),
                speed=float(d*3*km/(t[-1]-t[0])),score=score,reverse=control[0],strong=bool(strong)),a

def describe(m):
    state='Prüfkandidat, manuell bestätigen' if m['strong'] else 'Kein gesicherter Knoten'
    return (f"{state}. Die beste auswärts gerichtete Testspur führt von {m['start']} auf {m['end']} Pixel "
            f"in {m['seconds']:.1f} s. In {m['support']} von {m['total']} Bildern liegt ein lokaler Überschuss "
            f"ohne gleich starke seitliche Störung vor. Spurwert {m['score']:.2f}, Gegenrichtung {m['reverse']:.2f}. "
            f"Die Testgerade entspricht {m['speed']:.2f} km/s. Das ist keine bestätigte Materialgeschwindigkeit.")
