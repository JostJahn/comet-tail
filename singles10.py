from morph import *
from datetime import datetime
catalog=json.loads(Path('examples/features.json').read_text())
out={}
for tag,m in catalog.items():
 if not m['tracks']:continue
 meta=json.loads(Path('examples/tracks.json').read_text(encoding='utf8'))[tag]
 times=np.array([datetime.fromisoformat(x[0]).timestamp() for x in json.loads(Path('examples/swan'+tag+'.json').read_bytes())['frames']])
 times-=times[0]
 profiles=[]
 for src in ('clean','movie'):
  code=Path('morph.py').read_text(encoding='utf-8-sig').split(' out=[]')[0].replace('work/clean/',f'work/{src}/').replace('700','820')
  exec(code+' return cube,w,h')
  c,w,h=analyze(tag)
  a,b=np.array(meta['axis'])*[w,h];u=(b-a)/np.linalg.norm(b-a);scale=3348/np.linalg.norm(b-a)
  y=gf(gf(c.astype('f'),4,axis=1),6,axis=2)
  k=np.argmax(y[:,26:83],axis=1)+26
  take=lambda d:np.take_along_axis(y,(k+d)[:,None,:],axis=1)[:,0]
  peak=take(0)
  r=k+np.clip(.5*(take(-1)-take(1))/np.minimum(-1e-5,take(-1)-2*peak+take(1)),-.5,.5)
  amp=peak-(y[:,:10].mean(1)+y[:,-10:].mean(1))/2
  diff=lambda x:gf(x-.5*(np.roll(x,35,axis=1)+np.roll(x,-35,axis=1)),5,axis=1)
  profiles.append((r,amp,diff(r),diff(amp)))
 for f in m['tracks']:
  pts=f['pts'];base=np.array([times[s-1:t].mean() for s,t,*_ in pts])
  start,end=pts[0][0]-1,pts[-1][1]
  pos=np.interp(times[start:end],base,[(p[4]-100)/scale for p in pts])
  valid=[];kind=f['id'][2];sgn=-1 if '-' in f['id'] else 1
  for i,q in enumerate(pos,start):
   pair=[]
   for n,(r,amp,bend,ex) in enumerate(profiles):
    z=(ex if kind=='V' else bend)[i]*sgn
    loc=np.flatnonzero((z>np.roll(z,1))&(z>=np.roll(z,-1))&(abs(np.arange(len(z))-q)<=10)&(z>=(1 if kind=='V' and n else 3 if kind=='V' else 2))&(amp[i]>(3 if n else 12))&(abs(r[i]-54)<24))
    if not len(loc):break
    j=loc[np.argmin(abs(loc-q))]
    x=j+.5*(z[j-1]-z[j+1])/(z[j-1]-2*z[j]+z[j+1])
    pair.append((x,r[i,j]-54))
   if len(pair)==2 and abs(pair[0][0]-pair[1][0])<=10 and abs(pair[0][1]-pair[1][1])<=6:
    valid.append((i,*pair[0]))
  track={}
  for i,x,y in valid:
   v=a+x*u+y*np.array([-u[1],u[0]])
   track[str(i+1)]=[round(v[0]/w,7),round(v[1]/h,7),round(100+x*scale,2)]
  out[f['id']]=track
  print(f['id'],len(valid),end-start,flush=True)
Path('examples/singles.json').write_text(json.dumps(out,separators=(',',':')))
