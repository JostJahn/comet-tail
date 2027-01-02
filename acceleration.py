"""Diagnostic regressions in seconds and km or arcseconds."""
import numpy as np
def diagnostics(points,angular=False,reverse=None,star=None):
    if len(points)<6:return dict(label='Zu wenige Punkte',n=len(points))
    t,y=np.array(sorted(points,key=lambda p:p[0]),float).T
    span=np.ptp(t)
    if span<=0:return dict(label='Keine Zeitbasis',n=len(t))
    x=(t-t.mean())/span
    n=len(x)
    one=np.ones(n)
    def model(columns,penalty):
        matrix=np.column_stack(columns)
        b=np.linalg.lstsq(matrix,y,rcond=None)[0]
        fit=matrix@b
        res=y-fit
        score=n*np.log(max(1.e-12,res@res/n))+penalty*np.log(n)
        return b,score,fit,res
    _,b0,_,_=model([one,x],2)
    coef,bq,curve,res=model([one,x,x*x],3)
    # Continuous segmented fit. Count the scanned breakpoint as a parameter.
    candidates=range(max(3,n//4),min(n-2,n-n//4))
    bs,j,b,broken=min((p[1],i,p[0],p[2]) for i in candidates for p in [model([one,x,np.maximum(0,x-x[i])],4)])
    factor=3600 if angular else 1000
    acc=2*coef[2]/span**2*factor
    # Delete one contiguous time block at a time to assess sensitivity.
    drops=[]
    for block in np.array_split(np.arange(n),min(8,n//3)):
        keep=np.ones(n,bool);keep[block]=False
        drops.append(2*np.polyfit(x[keep],y[keep],2)[0]/span**2*factor)
    err=np.sqrt((len(drops)-1)*np.var(drops))
    stable=all(z*acc>0 for z in drops)
    good=n>=20 and span>=600 and np.max(np.diff(t))<span*.25
    clean=reverse is not None and reverse<.6 and star is not None and star>=5
    label='kurz oder lückenhaft' if not good else 'Stern-/Gegenspur prüfen' if not clean else 'brauchbare Spur'
    hint=bool(good and clean and b0-bq>=6 and abs(acc)>2*err and stable and bq<=bs+2)
    reason='Krümmungskandidat' if hint else 'Abschnittswechsel' if bs+6<b0 and bs+2<bq else 'keine robuste Krümmung'
    speed=60 if angular else 1
    return dict(n=n,label=label,reason=reason,span=float(span),acc=float(acc),err=float(err),dq=float(b0-bq),ds=float(b0-bs),
                v1=float(b[1]/span*speed),v2=float((b[1]+b[2])/span*speed),split=float(t[j]),stable=stable,
                curve=np.column_stack((t,curve)).tolist(),broken=np.column_stack((t,broken)).tolist(),hint=hint)
def assess(q,angular=False):
    return diagnostics(q['a'],angular,q.get('reverse'),q.get('star'))
def summary(q,angular=False):
    d=assess(q,angular)
    if 'acc' not in d:return d['label']
    unit='″/min²' if angular else 'm/s²'
    rev=q.get('reverse')
    star=q.get('star')
    control=(f"Gegenspur {rev:.0%} · Himmelsstreuung {star:.1f} Raster" if rev is not None and star is not None else 'Keine Sternkontrolle')
    return (f"{d['label']} · {d['reason']}\na = {d['acc']:+.2f} ± {d['err']:.2f} {unit}\n"
            f"Abschnitte {d['v1']:.2f} → {d['v2']:.2f} "+('″/min' if angular else 'km/s')+f" bei {d['split']/60:.1f} min\n"
            f"ΔBIC Parabel {d['dq']:.1f} · Abschnitte {d['ds']:.1f}\n{control}\n")
