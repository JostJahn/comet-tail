"""Short tracks in the original FITS strip samples. Never measure inpainted values."""
from pathlib import Path
import numpy as np, cv2 as cv, json,base64,datetime
from scipy.ndimage import gaussian_filter1d as gauss, maximum_filter1d
cv.setNumThreads(1)
def robust(z):
    z=z-np.nanmedian(z,axis=0)
    z-=np.nanmedian(z,axis=1,keepdims=True)
    return z/np.maximum(np.nanmedian(abs(z),axis=1,keepdims=True)*1.4826,1.e-6)
def profiles(cube):
    def band(y):
        a=cube[:,y-6:y+7,:]
        p=np.nanmedian(a,axis=1)
        p[np.isfinite(a).sum(axis=1)<7]=np.nan
        return p
    def detail(x):
        z=np.isfinite(x).astype('f')
        def weighted(r):
            w=gauss(z,r)
            return gauss(np.nan_to_num(x),r)/np.maximum(.01,w)
        d=weighted(3)-weighted(14)
        d[(gauss(z,3)<.65)|(z==0)]=np.nan
        return robust(d)
    l,r=band(10),band(60)
    c=detail(band(35)-(l+r)*.5)
    return c,detail(l),detail(r)
def peaks(z,l,r):
    a=np.where((z>=2)&(abs(l)<2.5)&(abs(r)<2.5),z,0.)
    # Establish a local maximum before applying distance or flank cuts.
    # Otherwise the first sample in the search interval could itself look like a peak.
    a=np.where(z==maximum_filter1d(np.nan_to_num(z,nan=-1.e6),11),a,0.)
    a[:,:35]=0;a[:,-20:]=0
    return a
def best(p,t,km,sign=1):
    # Join peaks at both ends of a 6, 10 or 16 frame interval. Recover
    # actual independent maxima within 12 detector pixels, then refit.
    n,w=p.shape
    out={'score':0.,'pts':[]}
    ii,jj=np.nonzero(p)
    loc=np.zeros((n,w),int)-1
    for d in (4,-4,3,-3,2,-2,1,-1,0):loc[ii,jj+d]=jj
    counts=np.bincount(ii,minlength=n)
    first=np.cumsum(counts)-counts
    for length in (6,10,16):
        e=ii+length-1
        g=e<n
        end=e[g]
        a=np.repeat(np.flatnonzero(g),counts[end])
        b=np.arange(len(a))+np.repeat(first[end]-np.cumsum(counts[end])+counts[end],counts[end])
        dt=t[ii[b]]-t[ii[a]]
        change=sign*(jj[b]-jj[a])
        ok=(change>=7)&(change*3*km<=dt*250)
        if not ok.any():continue
        a,b=a[ok],b[ok]
        k=ii[a,None]+np.arange(length)
        u=t[k]-t[k[:,0],None]
        pred=jj[a,None]+u/u[:, -1:]*(jj[b]-jj[a])[:,None]
        x=loc[k,np.rint(pred).astype(int)]
        valid=x>=0
        count=valid.sum(1)
        quality=np.where(valid,np.minimum(5,p[k,x]),0).sum(1)/length**.5
        ok=(count>=np.ceil(length*.65))&np.all(valid[:,:-1]|valid[:,1:],axis=1)&(quality>out['score'])
        for q in np.argsort(-quality*ok):
            if not ok[q] or quality[q]<=out['score']:break
            fi=k[q,valid[q]]
            xx=x[q,valid[q]]
            sec=t[fi]-t[fi[0]]
            y=100+3*xx
            slope,off=np.polyfit(sec,y,1)
            err=y-off-slope*sec
            if slope*sign<=0 or abs(slope)*km>250 or np.max(abs(err))>12.01 or abs(slope)*sec[-1]<18:continue
            se=km*np.sqrt(err.dot(err)/(len(fi)-2)/np.sum((sec-sec.mean())**2))
            out=dict(score=round(float(quality[q]),5),pts=[[int(i),int(j)] for i,j in zip(fi,xx)],
                     speed=float(slope*km),err=float(se),duration=float(sec[-1]),span=length)
            break
    return out
def process(tag):
    root=Path('work/clean')
    f=json.loads(Path('examples/frames.json').read_text())[tag]
    m=json.loads(Path(f'work/m{tag}.json').read_text())
    km=m['km']
    x0,y0,x1,y1=f['box']
    cx,cy=f['center']
    n=f['total']
    raw=json.loads(Path(f'examples/swan{tag}.json').read_bytes())
    ts=[datetime.datetime.fromisoformat(row[0]) for row in raw['frames']]
    t=np.array([(z-ts[0]).total_seconds() for z in ts])
    w,h=raw['width'],raw['height']
    a=np.load(f'work/strip{tag}.npy',mmap_mode='r')
    j=np.arange(a.shape[2])
    s=100+3*j
    index=np.clip(np.rint(m['off']+m['slope']*j).astype(int),36,197)
    row=index+np.arange(-35,36)[:,None]
    cross=-350+3*row
    ang=np.deg2rad(-23)
    x=(cx-x0+s*np.cos(ang)-cross*np.sin(ang)+.5)/(x1-x0)
    y=(cy-y0+s*np.sin(ang)+cross*np.cos(ang)+.5)/(y1-y0)
    cube=np.array([v[row,j] for v in a],dtype='f')
    masks=np.array([cv.imread(str(root/f'{tag}-{i:03}m.png'),0)[(h*y).astype(int),(w*x).astype(int)] for i in range(n)])
    cube[masks>0]=np.nan
    import warnings
    with warnings.catch_warnings():
        warnings.filterwarnings('ignore',message='All-NaN slice encountered')
        z,l,r=profiles(cube)
    p=peaks(z,l,r)
    track=best(p,t,km)
    rev=best(p,t,km,-1)
    rng=np.random.default_rng(20261231)
    null=[best(p[rng.permutation(n)],t,km)['score'] for _ in range(99)]
    track.update(reverse=rev['score'],shuffle=int(sum(v>=track['score'] for v in null)),km=km,
                 masked=round(float((masks>0).mean()*100),1),total=n,peaks=int(np.count_nonzero(p)))
    print(tag,track,flush=True)
    track['axis']=[[round(float(x[35,jj]),6),round(float(y[35,jj]),6)] for jj in (0,len(j)-1)]
    mark={i:[float(x[35,jj]),float(y[35,jj]),100+3*jj] for i,jj in track['pts']}
    frames=[[raw['frames'][i][0],mark.get(i),base64.b64encode((root/f'{tag}-{i:03}.png').read_bytes()).decode()] for i in range(n)]
    Path(f'examples/clear{tag}.json').write_text(json.dumps(dict(width=w,height=h,frames=frames),separators=(',',':')),encoding='ascii')
    np.save(f'work/clear{tag}.npy',z)
    Path(f'work/track{tag}.json').write_text(json.dumps(track),encoding='ascii')
if __name__=='__main__':
    for tag in ('18','12','20','21','28'):process(tag)
