"""Single-HDU FITS photometry and angular profiles for the Windows client."""
import csv
from datetime import datetime,timedelta
from pathlib import Path
import numpy as np
from dynamics import recurrence,wind_path,spiral

def load_frame(p):
    with open(p,'rb') as f:
        h={}
        while True:
            block=f.read(2880)
            if len(block)!=2880: raise ValueError(f'Unvollständiger FITS-Header in {p}')
            for i in range(0,2880,80):
                s=block[i:i+80].decode('ascii','replace')
                if s[:8].strip()=='END': break
                if s[8:10]=='= ':
                    v=s[10:].strip()
                    h[s[:8].strip()]=v.split("'")[1].strip() if v.startswith("'") else v.split('/')[0].strip()
            else: continue
            break
        if h.get('SIMPLE')!='T' or h.get('NAXIS')!='2':
            raise ValueError('Nur unkomprimierte 2D-FITS mit primärem Bild')
        dtype={8:'u1',16:'>i2',32:'>i4',-32:'>f4',-64:'>f8'}[int(h['BITPIX'])]
        shape=int(h['NAXIS2']),int(h['NAXIS1'])
        im=np.fromfile(f,dtype=dtype,count=shape[0]*shape[1]).reshape(shape).astype('f')
        im*=float(h.get('BSCALE',1))
        im+=float(h.get('BZERO',0))
        return im,h

def analyze(paths,center,cal,trial,progress,track=None):
    from knots import sample,search,describe
    strips=[]
    records=[]
    frames=[]
    for p in paths:
        a,h=load_frame(p)
        time=datetime.fromisoformat(h['DATE-OBS'].replace('Z','+00:00'))+timedelta(seconds=float(h['EXPTIME'])/2)
        frames.append((time,p,h))
    frames.sort()
    if len({t for t,p,h in frames})!=len(frames): raise ValueError('Doppelte Zeiten – Bearbeitungskopien entfernen')
    if len({tuple(h.get(k) for k in ('NAXIS1','NAXIS2','FILTER','XBINNING','YBINNING','OBJECT')) for t,p,h in frames})>1:
        raise ValueError('Objekt, Geometrie, Binning und Filter müssen übereinstimmen')
    masters=[load_frame(p) if p else None for p in cal]
    x,y=center
    yy,xx=np.mgrid[-100:101,-100:101]
    r=np.hypot(xx,yy)
    bins=(np.degrees(np.arctan2(yy,xx))%360//5).astype(int)
    rings=[np.where((r>=lo)&(r<hi)&(bins==k)) for lo,hi in [(20,45),(45,90)] for k in range(72)]
    for j,(time,p,h) in enumerate(frames):
        a,_=load_frame(p)
        for i,m in enumerate(masters):
            if m is None: continue
            b,bh=m
            if a.shape!=b.shape: raise ValueError('Mastergröße abweichend')
            if i==0:
                if abs(float(bh['EXPTIME'])-float(h['EXPTIME']))>.001: raise ValueError('Dark-Belichtungszeit abweichend')
                a-=b
            else:
                if bh.get('FILTER') and bh['FILTER']!=h.get('FILTER'):raise ValueError('Flat-Filter abweichend')
                if not np.isfinite(b).all() or b.min()<=0:raise ValueError('Ungültiges Flat')
                a/=b/np.median(b)
        if min(x,y,a.shape[1]-1-x,a.shape[0]-1-y)<140: raise ValueError('Mindestens 140 Pixel Rand erforderlich')
        cut=a[y-39:y+40,x-39:x+40]
        sm=np.lib.stride_tricks.sliding_window_view(cut,(15,15)).mean(axis=(-1,-2))
        dy,dx=np.unravel_index(sm.argmax(),sm.shape)
        if min(dx,dy,64-dx,64-dy)==0 or not np.isfinite(sm).all() or np.ptp(sm)==0:
            raise ValueError(f'Zentrum verloren bei {p.name}')
        x+=int(dx)-32
        y+=int(dy)-32
        if track: strips.append(sample(a,x,y,track[0],int(track[1])))
        cut=a[y-100:y+101,x-100:x+101]
        prof=np.array([np.median(cut[ix]) for ix in rings]).reshape(2,72)
        prof-=np.median(prof,axis=1)[:,None]
        if not np.isfinite(prof).all():raise ValueError('Ungültige Bildwerte')
        records.append([time.isoformat(),x,y,float(cut.max()),*list(5*prof.argmax(axis=1)+2.5),*prof.flatten().tolist()])
        progress(j+1,len(frames))
    result='Detektorwinkel ab rechts in Richtung steigender Zeilen. Keine WCS-Korrektur.\n'
    for i,zone in enumerate(['20–45','45–90']):
        angles=[z[4+i] for z in records]
        result+=f'{zone} px · erstes und letztes Maximum {angles[0]}° / {angles[-1]}°\n'
    if trial:
        period,tol=trial
        times=[(t-frames[0][0]).total_seconds() for t,p,h in frames]
        for per,n,c in recurrence(times,[z[6:78] for z in records],[period*3600],tol):
            result+=f'{period:g} h · {n} Paare · '+(f'Korrelation {c:.3f}' if n else 'keine Zeitabdeckung')+'\n'
    if track:
        times=[(t-frames[0][0]).total_seconds() for t,p,h in frames]
        m,values=search(np.array(strips),times,track[2])
        result+=describe(m)
        return result,records,(m,values,times)
    return result,records

def model(s):
    t,v,tau,wx,wy,wz,cx,cy,cz,ax,ay,az,period,expansion,radius=map(float,s.split())
    if not np.isfinite([t,v,tau,wx,wy,wz,cx,cy,cz,ax,ay,az,period,expansion,radius]).all(): raise ValueError('Endliche Werte erforderlich')
    d=wind_path(t,v,tau,(wx,wy,wz),(cx,cy,cz),(ax,ay,az))
    x,y=spiral(t,radius,period*3600,expansion)
    return f'Projizierte Strecke {d:.2f} km · Jet (x, y) = ({x:.2f}, {y:.2f}) km'
