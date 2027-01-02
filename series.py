"""Measurement of comet-centred strips, independently of the bundled examples."""
from pathlib import Path
from datetime import datetime,timezone,timedelta
from PIL import Image,ImageFilter,ImageOps
import numpy as np
import io,base64,math,json,csv
from astrometry import read_image
AU=149597870.7

def date_of(path):
    if path.suffix.lower() in ('.jpg','.jpeg'):
        with Image.open(path) as im:
            ex=im.getexif()
            info=ex.get_ifd(34665)
            stamp=info.get(36867) or ex.get(306)
            if not stamp:return None
            zone=info.get(36881) or info.get(36880)
            if not zone:return None
            return datetime.fromisoformat(stamp[:10].replace(':','-')+'T'+stamp[11:]+zone).astimezone(timezone.utc).replace(tzinfo=None)
    from astropy.io import fits
    with fits.open(path) as hdus:
        h=next((x.header for x in hdus if x.is_image and x.shape),hdus[0].header)
        if str(h.get('TIMESYS','UTC')).upper()!='UTC':return None
        stamp=h.get('DATE-AVG') or h.get('DATE-OBS')
        if not stamp or len(stamp)<16:return None
        t=datetime.fromisoformat(stamp.replace('Z','+00:00'))
        if t.tzinfo:t=t.astimezone(timezone.utc).replace(tzinfo=None)
        return t if h.get('DATE-AVG') else t+timedelta(seconds=float(h.get('EXPTIME',0))/2)

def timing(loaded,first='',step=''):
    if first or step:
        t=datetime.fromisoformat(first.replace('Z','+00:00'))
        if t.tzinfo:t=t.astimezone(timezone.utc).replace(tzinfo=None)
        gap=float(step)
        if gap<=0:raise ValueError('Positiven Zeitabstand angeben.')
        return [(t+timedelta(seconds=i*gap),r) for i,r in enumerate(loaded)]
    rows=[(date_of(r[0]),r) for r in loaded]
    if any(t is None for t,r in rows) or len({t for t,r in rows})!=len(rows):
        raise ValueError('UTC fehlt oder kommt mehrfach vor. Erste Bildmitte und Zeitabstand eintragen. JPG benötigt EXIF mit Zeitzone.')
    return sorted(rows,key=lambda a:a[0])

def smooth(a,r,axis=-1):
    # Gaussian approximation by three sliding means; avoid a full SciPy dependency.
    a=np.moveaxis(np.asarray(a,dtype='f'),axis,-1)
    for _ in range(3):
        q=np.pad(a,[(0,0)]*(a.ndim-1)+[(r+1,r)],mode='edge').cumsum(-1,dtype='d')
        a=((q[...,2*r+1:]-q[...,:-2*r-1])/(2*r+1)).astype('f')
    return np.moveaxis(a,-1,axis)

def stretch(path,measurement=False):
    a,_=read_image(path)
    a=a[::-1]
    sub=a[::5,::5].astype('f')
    med=np.nanmedian(sub);noise=max(.25,1.4826*np.nanmedian(abs(sub-med)))
    if not np.isfinite(med) or np.nanmax(sub)<=med:raise ValueError('Kein Bildkontrast in '+path.name)
    view=np.nan_to_num((a.astype('f')-med)/noise)
    display=Image.fromarray(np.uint8(np.clip(46+42*np.arcsinh(view/3),0,255)))
    # Keep linear, noise-normalized detector data independent of display gamma.
    return (display,Image.fromarray(view)) if measurement else display

def locate(im,guess=None):
    small=im.copy();small.thumbnail((1100,1100))
    scale=im.width/small.width
    a=np.asarray(small,dtype='f')
    # A coma is more extended than the bright core of a star.
    g=np.asarray(small.filter(ImageFilter.GaussianBlur(6)),dtype='f')
    response=g-np.asarray(small.filter(ImageFilter.GaussianBlur(25)),dtype='f')
    response[:12]=response[-12:]=-1
    response[:,:12]=response[:,-12:]=-1
    if guess is not None:
        yy,xx=np.ogrid[:a.shape[0],:a.shape[1]]
        response[(xx-guess[0]/scale)**2+(yy-guess[1]/scale)**2>35**2]=-1
    y,x=np.unravel_index(response.argmax(),a.shape)
    if response[y,x]<3:raise ValueError('Keine sichere Koma. Startzentrum und Bildqualität prüfen.')
    local=np.maximum(0,a[y-10:y+11,x-10:x+11]-np.median(a[y-10:y+11,x-10:x+11]))
    yy,xx=np.mgrid[-10:11,-10:11]
    center=(np.array([x,y])+.5+np.array([(local*xx).sum(),(local*yy).sum()])/max(1,local.sum()))*scale
    return center,small,scale

def direction(small,center):
    a=np.asarray(small.filter(ImageFilter.GaussianBlur(4)),dtype='f')
    theta=np.arange(360)*np.pi/180
    d=np.arange(24,min(420,max(a.shape)//2),2)
    x=np.rint(center[0]+np.cos(theta[:,None])*d).astype(int)
    y=np.rint(center[1]+np.sin(theta[:,None])*d).astype(int)
    mask=(x>=0)&(y>=0)&(x<a.shape[1])&(y<a.shape[0])
    z=a[y.clip(0,a.shape[0]-1),x.clip(0,a.shape[1]-1)]
    z=np.where(mask,z,np.nan)
    bg=np.nanmedian(z,axis=0)
    score=np.nansum(np.clip(z-bg,-5,20),axis=1)
    if np.max(score)<max(30,np.median(score)+2*np.std(score)):raise ValueError('Schweifachse unsicher. Winkel im angezeigten Bild vorgeben.')
    return theta[score.argmax()]

def geometry(im,c,phi):
    e=np.array([np.cos(phi),np.sin(phi)])
    bounds=np.array(im.size)-1
    reach=min((b-x)/v if v>0 else -x/v for b,x,v in zip(bounds,c,e) if abs(v)>1e-8)
    return e,reach

def strip(im,c,e,length):
    # Along-tail pixel 65 is the centre. Mask the edge of the detector separately.
    s=length/855;u,v=e*s
    coeff=(u,-v,c[0]-65*u+236*v,v,u,c[1]-65*v-236*u)
    raw=im.transform((960,472),Image.Transform.AFFINE,coeff,Image.Resampling.BILINEAR,fillcolor=46)
    a=np.asarray(raw,dtype='f')
    blurred=np.asarray(raw.filter(ImageFilter.GaussianBlur(3)),dtype='f')
    diff=a-blurred
    noise=max(1.,np.median(abs(diff))*1.4826)
    mask=Image.fromarray(np.uint8((diff>max(12,4*noise))|(a>210))*255).filter(ImageFilter.MaxFilter(9))
    valid=np.asarray(mask)==0
    valid[211:262,40:91]=True
    def blur(x):return smooth(smooth(x,6),6,0)
    avg=blur(a*valid)/np.maximum(.01,blur(valid))
    clean=np.where(valid,a,avg)
    clean=np.asarray(Image.fromarray(np.uint8(np.clip(clean,0,255))).filter(ImageFilter.GaussianBlur(1.6)),dtype='f')
    y,x=np.ogrid[:472,:960]
    X=coeff[0]*x+coeff[1]*y+coeff[2];Y=coeff[3]*x+coeff[4]*y+coeff[5]
    inside=(X>=1)&(Y>=1)&(X<im.width-2)&(Y<im.height-2)
    return a,clean,inside,valid

def native_band(image,c,e,length):
    # Rotate the detector strip at native or finer sampling before filtering.
    # Work in floating point. Coordinates refer to pixel centres.
    n=int(np.ceil(length/855))
    u,v=e*(length/855/n)
    w,h=855*n,109*n
    coeff=(u,-v,c[0]+v*h/2-u*n/2,v,u,c[1]-u*h/2-v*n/2)
    a=np.asarray(image.transform((w,h),Image.Transform.AFFINE,coeff,Image.Resampling.BILINEAR),dtype='f')
    def blocks(z):return z.reshape(109,n,855,n).mean((1,3))
    # Mask compact positive residuals before spatial or temporal averaging.
    residual=a-smooth(smooth(a,n),n,0)
    sigma=max(.01,1.4826*np.median(abs(residual[::3,::3])))
    bright=blocks((residual>5*sigma).astype('f'))>.075
    valid=np.asarray(Image.fromarray(np.uint8(bright)*255).filter(ImageFilter.MaxFilter(5)))==0
    # Local linear gain of the standard display at the background.
    # Limit the influence of saturated stars on the independent control
    # profile. Preserve linear response throughout the faint tail.
    raw=14*blocks(np.minimum(a,8.0))
    bg=smooth(smooth(raw*valid,5),5,0)/np.maximum(.001,smooth(smooth(valid,5),5,0))
    clean=np.where(valid,raw,bg)
    return np.stack([clean,raw]),valid


def profile(a,fine=False):
    y=smooth(smooth(a,3 if fine else 4,0),5 if fine else 6)
    k=y[26:83].argmax(0)+26
    idx=np.arange(len(k))
    p=y[k,idx];l=y[k-1,idx];r=y[k+1,idx]
    ridge=k+.5*(l-r)/np.minimum(-1e-6,l+r-2*p)
    amp=p-(y[:10].mean(0)+y[-10:].mean(0))/2
    baseline=27 if fine else 35
    wide=49 if fine else 65
    delta=lambda x:smooth(x-.5*(np.roll(x,baseline)+np.roll(x,-baseline)),5)
    bend=delta(ridge)
    broad=smooth(ridge-.5*(np.roll(ridge,wide)+np.roll(ridge,-wide)),5)
    # Opposite lobes 35 px off a single bend disappear with a wider baseline.
    bend=np.where(bend*broad>.4*bend*bend,bend,0)
    return ridge,amp,bend,delta(amp)

def peaks(prof,kind,valid,fine=False):
    ridge,amp,bend,ex=prof
    z=ex if kind=='V' else bend if kind=='K+' else -bend
    lim=3 if kind=='V' else 1.8
    if fine:lim=.65 if kind=="V" else 1.45
    pos=np.arange(len(z))
    good=(pos>64)&(pos<len(z)-65)&(abs(ridge-54)<24)&(amp>(2.6 if fine else 5))&(z>lim)&valid
    found=[]
    for j in np.flatnonzero(good&(z>np.roll(z,1))&(z>=np.roll(z,-1))):
        # A bend produces opposite-signed side lobes around one baseline away.
        if kind!='V' and np.max(np.abs(bend[j-48:j+49]))>(1.7 if fine else 1.3)*z[j]:continue
        x=j+.5*(z[j-1]-z[j+1])/(z[j-1]+z[j+1]-2*z[j])
        found.append((float(x),float(ridge[j]-54)))
    return found

def matched(pair,kind,valid,fine=False):
    a,b=[peaks(p,kind,valid,fine) for p in pair]
    return [p for p in a if any(abs(q[0]-p[0])<=10 and abs(p[1]-q[1])<=6 for q in b)]

def fit(points):
    if len(points)<2:return None,None,[]
    t,x=np.asarray(points).T
    v,c=np.polyfit(t,x,1)
    se=np.sqrt(((x-v*t-c)**2).sum()/((t-t.mean())**2).sum()/(len(t)-2)) if len(t)>2 else None
    return float(v),None if se is None else float(se),[[float(i),float(c+v*i)] for i in [t.min(),t.max()]]

def paths(samples,t,factors=None):
    # Longest compatible sequences first. At most one missing group in a row.
    pool=[]
    for i,starts in enumerate(samples):
        for j in range(len(t)-1,i+2,-1):
            for x,_ in starts:
                for y,_ in samples[j]:
                    if y-x<14:continue
                    # Exclude impossible links before they consume shorter tracks.
                    if factors is not None and abs(y*factors[j]-x*factors[i])>240*(t[j]-t[i]):continue
                    pts=[]
                    for k in range(i,j+1):
                        z=x+(y-x)*(t[k]-t[i])/(t[j]-t[i])
                        p=min(samples[k],key=lambda q:abs(q[0]-z),default=None)
                        if p and abs(p[0]-z)<=9:pts.append((k,*p))
                    if len(pts)<max(4,.75*(j-i+1)) or max(np.diff([k for k,*_ in pts]))>2:continue
                    v,se,_=fit([(t[k],q) for k,q,_ in pts])
                    if abs(v)<2*se:continue
                    pool.append((len(pts),-se,pts))
    used=[]
    for _,__,pts in sorted(pool,reverse=True):
        if any(sum(k in prev and abs(prev[k]-x)<22 for k,x,_ in pts)>=2 for prev in used):continue
        used.append({k:x for k,x,_ in pts})
        yield pts


def remote_geometry(code,station,dates):
    from urllib.request import urlopen
    from urllib.parse import urlencode
    start=dates[0].replace(minute=0,second=0,microsecond=0)
    end=dates[-1]+timedelta(hours=1)
    if end-start>timedelta(days=10):raise ValueError('Pro Aufruf höchstens zehn Tage für JPL. Serie in Nächte trennen.')
    fmt='%Y-%m-%d %H:%M'
    args=dict(COMMAND=code,CENTER=station or '500@399',START_TIME=start.strftime(fmt),STOP_TIME=end.strftime(fmt),STEP_SIZE='1 h',QUANTITIES='19,20,23,24,27',CSV_FORMAT='YES',OBJ_DATA='NO')
    url='https://ssd.jpl.nasa.gov/api/horizons.api?'+urlencode(dict(format='text',**{k:"'"+v+"'" for k,v in args.items()}))
    with urlopen(url,timeout=40) as res:txt=res.read().decode()
    if '$$SOE' not in txt:raise ValueError('Horizons meldet kein eindeutiges Ziel. Nummer und Station prüfen.')
    rows=[]
    for line in txt.split('$$SOE')[1].split('$$EOE')[0].strip().splitlines():
        p=line.split(',')
        rows.append([float(p[i]) for i in [3,5,9]])
    query=[(d-start).total_seconds()/3600 for d in dates]
    if len(rows)<2 or max(query)>len(rows)-1:raise ValueError('Horizons deckt die Serie nicht ab.')
    return [np.interp(query,np.arange(len(rows)),p) for p in np.array(rows).T]

def omni(mid):
    import urllib.request
    for host in ['omniweb','spdf','cdaweb']:
        try:
            url=f'https://{host}.gsfc.nasa.gov/pub/data/omni/low_res_omni/omni2_{mid.year}.dat'
            with urllib.request.urlopen(url,timeout=25) as f:
                for line in f:
                    q=line.split()
                    if len(q)>24 and list(map(int,q[:3]))==[mid.year,mid.timetuple().tm_yday,mid.hour]:
                        v=float(q[24])
                        if 0<v<9999:return v
        except (ValueError,OSError):pass
    return None

def analyze(loaded,opt,folder,progress):
    if len(loaded)<4:raise ValueError('Mindestens vier Aufnahmen, besser 20 oder mehr.')
    if any(not r[1] for r in loaded):raise ValueError('Es gibt ungelöste Aufnahmen. Nur gelöste LIGHTs zusammen laden.')
    pairs=timing(loaded,opt.get('first',''),opt.get('step',''))
    dates,files=zip(*pairs)
    n=len(pairs)
    t=np.array([(d-dates[0]).total_seconds() for d in dates])
    mid=dates[n//2]
    def series(k):
        x=opt.get(k)
        if x in (None,''):return None
        a=float(x)
        if not math.isfinite(a) or a<=0:raise ValueError('Nur positive endliche Werte verwenden.')
        return np.full(n,a)
    dist,alpha,sun=map(series,['delta','alpha','sun'])
    wind=series('wind')
    wind=wind[0] if wind is not None else None
    if opt.get('target'):
        progress(0,n,'Horizons')
        sun,dist,alpha=remote_geometry(opt['target'],opt.get('station',''),dates)
    if opt.get('omni'):
        progress(0,n,'OMNI')
        wind=omni(mid)
    if alpha is not None and np.max(alpha)>=180:raise ValueError('Phasenwinkel muss zwischen 0 und 180 Grad liegen.')
    lag=(1-sun[n//2])*AU/wind/3600 if wind and sun is not None else None
    angular=dist is None
    first_scale=files[0][1][1]
    center=None
    if opt.get('center'):center=np.array([float(i) for i in opt['center'].split()])
    if center is not None and center.shape!=(2,):raise ValueError('Startzentrum als x y eingeben.')
    frames=[];masks=[];individual=[];grouped=[];info={}
    groups=np.array_split(np.arange(n),max(4,round(n/5)))
    chunk=[]
    gt=np.array([np.mean(t[g]) for g in groups])
    for j,(date,(p,sol,_,dest)) in enumerate(pairs):
        progress(j,n,p.name)
        im,detector=stretch(p,True)
        wcs,scale,*_=sol
        if not j:shape=im.size
        if im.size!=shape or abs(scale/first_scale-1)>.02:raise ValueError('Serien mit gleicher Bildgröße und Skala verwenden.')
        center,small,shrink=locate(im,center)
        if not j:
            phi=math.radians(float(opt['angle'])) if opt.get('angle') else direction(small,center/shrink)
            e,reach=geometry(im,center,phi)
            length=min(reach*.91,.92*max(im.size))
            if length<160:raise ValueError('Zu wenig Platz entlang der Achse. Koma und Winkel prüfen.')
            offset=np.array([e[0],-e[1]])
            skyvec=wcs.pixel_scale_matrix@offset
            per=first_scale*length/855
            fine=3<=length/855<=9 and p.suffix.lower() not in (".jpg",".jpeg")
        pix=np.linalg.solve(wcs.pixel_scale_matrix,skyvec)
        e=pix*[1,-1]/np.linalg.norm(pix)
        a,b,inside,mask=strip(im,center,e,length*first_scale/scale)
        for label,arr in [('raw',a),('clean',b)]:
            Image.fromarray(arr.astype('uint8')).save(folder/f'{label}{j}.png',compress_level=1)
        if j==n//2:
            im.thumbnail((1400,1050))
            im.save(folder/'field.png')
            c=center*im.width/shape[0];u=e*length*first_scale/scale/855*im.width/shape[0]
            box=[(c+u*x+u[::-1]*[-1,1]*y).tolist() for x,y in [(-65,-236),(895,-236),(895,236),(-65,236)]]
            info=dict(box=box,angle=round(float(np.degrees(np.arctan2(e[1],e[0])))%360,2),utc=date.isoformat(timespec='seconds'))
        imgs=np.stack([b[182:291,65:920],a[182:291,65:920]])
        ok=inside[182:291,65:920].all(0)&(mask[212:261,65:920].mean(0)>.55)
        if fine:
            imgs,valid=native_band(detector,center,e,length*first_scale/scale)
            ok=inside[182:291,65:920].all(0)&(valid[30:79].mean(0)>.55)
        frames.append([date.isoformat(),p.name,*center.tolist(),*e.tolist(),float(scale)])
        chunk.append(imgs);masks.append(ok)
    return measure(files,dates,frames,chunk,masks,per,shape,dist,alpha,wind,lag,info,folder,progress,fine,bool(opt.get('first')),int(opt.get('count',5)))

def shifts(images,frames,files,shape,per,progress):
    # Map comet centres to the first tangent plane. All strips share a
    # celestial direction and angular pitch, so only translations remain.
    w=files[0][1][0]
    _,_,cx,cy,ux,uy,sc=frames[0]
    axes=np.array([[ux,uy],[-uy,ux]])*sc/per
    offsets=[]
    for f,(_,_,a,b,*_) in zip(files,frames):
        sky=f[1][0].all_pix2world([[a-.5,shape[1]-b-.5]],0)
        px,py=w.all_world2pix(sky,0)[0]
        offsets.append(axes@np.array([px+.5-cx,shape[1]-py-.5-cy]))
    offsets=np.array(offsets)
    return offsets

def temporal(images,frames,files,shape,per,progress):
    offsets=shifts(images,frames,files,shape,per,progress)
    # Use only compact positive spatial residuals. A temporal median of
    # unfiltered intensities would remove broad sections of a slow tail.
    fields=[]
    for pair in images:
        a=pair[1]
        fields.append(Image.fromarray(a-smooth(smooth(a,3),3,0)))
    for i,(pair,offset) in enumerate(zip(images,offsets)):
        progress(i,len(images),'WCS-Sternmodell')
        candidates=np.where(np.linalg.norm(offsets-offset,axis=1)>4)[0]
        if len(candidates)<4:yield pair;continue
        samples=[]
        for j in candidates[np.linspace(0,len(candidates)-1,min(11,len(candidates))).astype(int)]:
            dx,dy=offset-offsets[j]
            samples.append(np.asarray(fields[j].transform((855,109),Image.Transform.AFFINE,
                (1,0,dx,0,1,dy),Image.Resampling.BILINEAR)))
        model=np.maximum(0,np.median(samples,axis=0))
        # Do not subtract a source twice where the spatial filter removed it.
        left=np.maximum(0,model-np.maximum(0,pair[1]-pair[0]))
        yield np.stack((pair[0]-left,pair[1]))

def measure(files,dates,frames,images,masks,per,shape,dist,alpha,wind,lag,info,folder,progress,fine,manual,count=5):
    n=len(files);angular=dist is None
    t=np.array([(d-dates[0]).total_seconds() for d in dates])
    groups=np.array_split(np.arange(n),max(4,math.ceil(n/min(n,max(1,count))))) if count!=5 else np.array_split(np.arange(n),max(4,round(n/5)))
    gt=np.array([np.mean(t[g]) for g in groups])
    individual=[];grouped=[];chunk=[]
    for j,imgs in enumerate(temporal(images,frames,files,shape,per,progress)):
        individual.append([profile(z,fine) for z in imgs])
        chunk.append(imgs)
        if j==groups[len(grouped)][-1]:
            grouped.append([profile(z,fine) for z in np.median(chunk,axis=0)])
            chunk=[]
    progress(n,n,'Spuren vergleichen')
    units='″/min' if angular else 'km/s'
    factor=per*(np.full(n,60.) if angular else dist*AU*np.pi/648000)
    gf=[factor[g].mean() for g in groups]
    tracks=[];motion={};widths={};points=[];stationary=0
    for kind in ('K+','K-','V'):
        singles=[matched(p,kind,v,fine) for p,v in zip(individual,masks)]
        peaks_by_group=[matched(p,kind,np.mean([masks[i] for i in g],0)>.5,fine) for g,p in zip(groups,grouped)]
        for pts in paths(peaks_by_group,gt,None if angular else gf):
            progress(n,n,kind)
            k=kind+str(len(tracks)+1)
            lo,hi=int(groups[pts[0][0]][0]),int(groups[pts[-1][0]][-1])
            base=np.array([gt[i] for i,x,y in pts])
            b=[[float(gt[i]),float(x*gf[i])] for i,x,y in pts]
            v,se,lb=fit(b)
            if not angular and abs(v)>240:continue
            ys=[y for _,x,y in pts]
            xs=[x for _,x,y in pts]
            a=[];hits=[];width=[]
            for j in range(lo,hi+1):
                pred=np.interp(t[j],base,xs)
                p=min(singles[j],key=lambda q:abs(q[0]-pred),default=None)
                if p is None or abs(p[0]-pred)>10:continue
                x,y=p
                hits.append((j,x,y))
                a.append([float(t[j]),float(x*factor[j])])
                width.append(36+abs(y))
            if len(hits)<3:continue
            new,err,la=fit(a)
            if new<=0 or v<=0 or abs(new)<2*err or new*v<=0:continue
            # Compare positions in a common celestial frame. A stationary
            # field source can drift rapidly through a comet-centred strip.
            sky=[]
            for idx,x,y in hits:
                _,_,cx,cy,ux,uy,sc=frames[idx]
                step=per/sc
                ra,dec=files[idx][1][0].all_pix2world([[cx+(x*ux-y*uy)*step-.5,shape[1]-cy-(x*uy+y*ux)*step-.5]],0)[0]
                sky.append((ra,dec))
            ra,dec=np.array(sky).T
            east=np.degrees(np.unwrap(np.radians(ra)))*np.cos(np.radians(dec.mean()))
            sep=3600*np.hypot(east-np.median(east),dec-np.median(dec))
            if np.percentile(sep,80)<3*per:
                stationary+=1
                continue
            def axial(value,seconds):
                if angular or alpha is None:return None
                sin=np.sin(np.deg2rad(np.interp(seconds,t,alpha)))
                return float(value/sin) if sin>.01 else None
            row=[k,len(a),new,err,v,se,new-v,axial(new,np.mean(np.array(a)[:,0])),axial(v,np.mean(base))]
            reverse=sum(any(abs(u-(xs[0]+xs[-1]-np.interp(t[i],base,xs)))<10 for u,_ in singles[i])
                        for i in range(lo,hi+1))
            tracks.append(dict(row=row,a=a,b=b,la=la,lb=lb,reverse=reverse/len(hits),star=float(np.percentile(sep,80)/per)))
            def mark(i,x,y):return [i+1,i+1,(65+x)/960,(236+y)/472,x]
            actual=[mark(*h) for h in hits]
            sm=[]
            for i in range(lo,hi+1):
                near=sorted(hits,key=lambda q:abs(t[q[0]]-t[i]))[:7]
                dt=np.array([t[h[0]]-t[i] for h in near])
                xy=np.linalg.lstsq(np.stack([np.ones_like(dt),dt],axis=1),np.array([h[1:] for h in near]),rcond=None)[0][0]
                sm.append(mark(i,*xy))
            motion[k]=dict(actual=actual,smooth=sm)
            widths[k]=float(np.median(width))
            points.extend([k,i+1,frames[i][0],frames[i][1],x,y,x*factor[i]/(60 if angular else 1)] for i,x,y in hits)
    if angular:
        for q in tracks:
            for field in ('a','b','la','lb'):
                for point in q[field]:point[1]/=60
    import tracking
    offsets=shifts(images,frames,files,shape,per,progress)
    if (folder/'raw0.png').is_file():
        source=[Image.open(folder/f'raw{j}.png').convert('L') for j in range(n)]
        for j,im in enumerate(tracking.clean_frames(source,offsets,lambda j:progress(j,n,'WCS-Film'))):
            im.save(folder/f'wcs{j}.png',compress_level=1)
    result=dict(seconds=t.tolist(),skyOffsets=offsets.tolist(),peaks=[tracking.candidates(p,m,fine) for p,m in zip(individual,masks)],kinds={k:k.rstrip('0123456789') for k in motion},stationary=stationary,tracks=tracks,motion=motion,widths=widths,frames=frames,units=units,info=info,wind=wind,lag=lag,
        delta=float(dist[n//2]) if not angular else None,alpha=float(alpha[n//2]) if alpha is not None else None,
        start=dates[0].strftime('%H:%M:%S'),group=len(groups),points=points,manual=manual,axes=[[65/960,236/472,1/960,0]]*n,per=per,factors=(factor/(60 if angular else 1)).tolist())
    (folder/'result.json').write_text(json.dumps(result,ensure_ascii=False,allow_nan=False),encoding='utf8')
    return result

def export(result,path):
    with open(path,'w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f,delimiter=';')
        def write(row):writer.writerow([format(v,'.7g').replace('.',',') if isinstance(v,float) else v for v in row])
        write(['Spur','Bilder','Einzel','SE Einzel','Gruppe','SE Gruppe','Differenz','Axial Einzel','Axial Gruppe','Einheit','Delta AE','Phase °','Wind Erde km/s','Laufzeit h'])
        for q in result['tracks']:
            write(q['row']+[result[k] for k in ('units','delta','alpha','wind','lag')])
        write([])
        write(['Spur','Bild','UTC','Datei','Abstand Streifenpixel','Querposition','Abstand ″' if result['units']=='″/min' else 'Abstand km','Manuell'])
        edited={q['row'][0]:q.get('edited',[]) for q in result['tracks']}
        for row in result['points']:write(list(row)+['ja' if row[1] in edited[row[0]] else 'nein'])
        write([])
        from acceleration import assess
        write(['Spur','a in '+('″/min²' if result['units']=='″/min' else 'm/s²'),'Blockfehler','ΔBIC Parabel','ΔBIC Teilfit','Wechsel s','v vorher','v danach','Gegenquote','Streuung Raster','Qualität','Deutung'])
        for q in result['tracks']:
            d=assess(q,result['units']=='″/min')
            write([q['row'][0]]+[d.get(k) for k in ('acc','err','dq','ds','split','v1','v2')]+[q.get('reverse'),q.get('star'),d['label'],d.get('reason')])
        write([])
        write(['Spur','Gruppenmitte s','Gruppenabstand'])
        for q in result['tracks']:
            for t,d in q['b']:write([q['row'][0],t,d])
