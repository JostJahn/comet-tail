"""Co-moving sky, feature candidates and display coordinates."""
import numpy as np
from PIL import Image,ImageFilter
import io,base64
def candidates(pair,mask,fine):
    from series import matched
    return {k:[[round(x,3),round(y,3)] for x,y in matched(pair,k,mask,fine)] for k in ('K+','K-','V')}
def clean_frames(images,offsets,progress=lambda i:None):
    # All frames refer to the coma, with the same nominal angular pitch.
    # Register compact residuals to the sky; translating broad emission would
    # incorrectly subtract the tail. No filled edge contributes as a star.
    fields=[]
    for im in images:
        b=np.asarray(im.filter(ImageFilter.GaussianBlur(3)),dtype='f')
        fields.append(Image.fromarray(np.int16(np.asarray(im,dtype='f')-b).astype('f')))
    offsets=np.asarray(offsets)
    for i,im in enumerate(images):
        progress(i)
        ids=np.where(np.linalg.norm(offsets-offsets[i],axis=1)>4)[0]
        if len(ids)<4:yield im.copy();continue
        samples=[]
        for j in ids[np.linspace(0,len(ids)-1,min(11,len(ids))).astype(int)]:
            dx,dy=offsets[i]-offsets[j]
            samples.append(np.asarray(fields[j].transform(im.size,Image.Transform.AFFINE,(1,0,dx,0,1,dy),Image.Resampling.BILINEAR)))
        a=np.asarray(im,dtype='f')
        model=np.maximum(0,np.median(samples,axis=0))
        yield Image.fromarray(np.clip(a-model,0,255).astype('uint8'))
def project(r,i,x,y):
    u,v,a,b=r['axes'][i];ratio=r.get('aspect',960/472)
    return [i+1,i+1,u+a*x-b*y/ratio,v+b*x+a*y*ratio,x]
def expected(q,r,i):
    a,b=q['la']
    return (a[1]+(b[1]-a[1])*(r['seconds'][i]-a[0])/(b[0]-a[0]))/r['factors'][i]
def cross(p,r):
    u,v,a,b=r['axes'][p[0]-1];ratio=r.get('aspect',960/472)
    return ((p[3]-v)*a-(p[2]-u)*b)*ratio/((ratio*a)**2+b*b)
def predict(q,r,m,i):
    pts=m['actual']
    if not pts:return None
    ids=[p[0]-1 for p in pts]
    if i in ids:return pts[ids.index(i)],False
    if i<ids[0] or i>ids[-1]:x=expected(q,r,i)
    else:x=float(np.interp(r['seconds'][i],[r['seconds'][j] for j in ids],[p[4] for p in pts]))
    y=float(np.interp(i,ids,[cross(p,r) for p in pts]))
    return project(r,i,x,y),True
def refine(q,r,m,count):
    k=q['row'][0]
    if k not in r['kinds']:raise ValueError('Keine Profilzuordnung für diese ältere Spur.')
    kind=r['kinds'][k]
    t=np.array(r['seconds'])
    def find(rev):
        hits=[]
        for i,c in enumerate(r['peaks']):
            x=expected(q,r,i)
            if rev:x=(q['la'][0][1]+q['la'][1][1])/r['factors'][i]-x
            y=cross(min(m['actual'],key=lambda p:abs(p[0]-i-1)),r)
            opts=[(abs(u-x)+.35*abs(v-y),u,v) for u,v in c.get(kind,[]) if abs(u-x)<=10 and abs(v-y)<=9]
            if opts:
                _,u,v=min(opts)
                hits.append(project(r,i,u,v))
        return [p for p in hits if sum(abs(z[0]-p[0])<=count-1 for z in hits)>=count]
    hits=find(False)
    if len(hits)<3:raise ValueError('Zu wenige bestätigte Treffer. Die bisherige Spur bleibt erhalten.')
    sky=np.array([np.array(r['skyOffsets'][p[0]-1])+[p[4],cross(p,r)] for p in hits])
    spread=float(np.percentile(np.linalg.norm(sky-np.median(sky,axis=0),axis=1),80))
    reverse=len(find(True))/len(hits)
    if spread<3 or reverse>=1:raise ValueError('Stern oder gleich starke Gegenbewegung. Die bisherige Spur bleibt erhalten.')
    if np.polyfit([t[p[0]-1] for p in hits],[p[4]*r['factors'][p[0]-1] for p in hits],1)[0]<=0:raise ValueError('Keine auswärts laufende Spur.')
    return hits,spread,reverse
