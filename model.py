"""Comet Tail. Inputs are signed, unwrapped distances along one fixed axis."""
import math,statistics,csv
def measure(rows,scale,delta,wind):
    if len(rows)<3 or not all(math.isfinite(x) for r in rows for x in r) or not all(math.isfinite(x) and x>0 for x in (scale,delta,wind)):
        raise ValueError("Mindestens drei Messungen und positive endliche Parameter erforderlich.")
    t,r,a=zip(*sorted(rows))
    if len(set(t))!=len(t):
        raise ValueError("Zeitpunkte müssen verschieden sein.")
    x=[v-statistics.mean(t) for v in t]
    d=sum(v*v for v in x)
    def fit(y):
        slope=sum(i*(j-statistics.mean(y)) for i,j in zip(x,y))/d
        error=math.sqrt(sum((j-statistics.mean(y)-i*slope)**2 for i,j in zip(x,y))/(len(x)-2)/d)
        return slope,error
    k=149597870.7*delta*math.radians(scale/3600)
    v,e=fit([p*k for p in r])
    w,s=fit(a)
    out=f"{len(t)} Punkte · {k:.2f} km/Pixel\nProjiziert  {v:.4g} ± {e:.3g} km/s\nWinkelrate  {3600*w:.4g} ± {3600*s:.3g} °/h\n"
    if abs(w)>3*s:
        out+=f"360° bei konstanter Rate  {0.1/abs(w):.4g} h\n"
    else:
        out+="Keine signifikante Winkelrate\n"
    return out+f"Wind im selben Zeitfenster  {wind*(max(t)-min(t)):,.0f} km (Szenario)\nFehler nur aus Fitstreuung. Keine Kernperiode abgeleitet."
def readrows(data):
    return [tuple(float(z.strip().replace(',','.')) for z in line.split(';')) for line in data.splitlines() if line.strip()]
