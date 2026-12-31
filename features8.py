import numpy as np,json,datetime as dt
from scipy.ndimage import gaussian_filter1d as gf
from scipy.signal import find_peaks
from pathlib import Path
from PIL import Image
tags='12 18 20 21 28'.split()
geo={}
for l in Path('work/geo8.txt').read_text().split('$$SOE')[1].split('$$EOE')[0].strip().splitlines():
 a=l.split(',');geo[dt.datetime.strptime(a[0].strip(),'%Y-%b-%d %H:%M')]=np.array([float(a[j]) for j in (3,5,7,9)])
wind={dt.datetime(2025,1,1)+dt.timedelta(days=int(x[1])-1,hours=int(x[2])):float(x[24]) for x in map(str.split,Path('work/omni25.dat').read_text().splitlines())}
data={}
for tag in tags:
 m=json.loads(Path('examples/tracks.json').read_text(encoding='utf8'))[tag]
 a,b=np.array(m['axis']);w,h=Image.open('work/movie/'+tag+'-000.png').size
 e=(b-a)*[w,h];scale=3348/np.linalg.norm(e);e/=np.linalg.norm(e)
 raw=json.loads(Path('examples/swan'+tag+'.json').read_bytes())['frames']
 ts=[dt.datetime.fromisoformat(x[0]) for x in raw]
 t=np.array([(u-ts[0]).total_seconds() for u in ts])
 def geometry(s):
  u=ts[0]+dt.timedelta(seconds=s);hour=u.replace(minute=0,second=0,microsecond=0)
  f=(u-hour).total_seconds()/3600
  return geo[hour]*(1-f)+geo[hour+dt.timedelta(hours=1)]*f
 r,d,elong,alpha=geometry(t.mean())
 u=ts[len(ts)//2].replace(minute=0,second=0,microsecond=0)
 sw=wind[u]
 lag=(1-r)*149597870.7/sw/3600 if sw<9999 else None
 report=dict(alpha=round(alpha,2),angle=round(180-alpha-elong,1),wind=sw,lag=round(lag,1) if lag else None,hour=u.strftime('%d.%m. %H'),tracks=[])
 data[tag]=report
 print(tag,report,flush=True)
 clean,orig=[np.load('work/'+src+tag+'g.npy') for src in ('clean','movie')]
 groups=np.array_split(np.arange(len(ts)),len(clean))
 times=np.array([t[g].mean() for g in groups])
 choices=[]
 for kind,idx,sign in [('K+',2,1),('K-',2,-1),('V',3,1)]:
  def peaks(c,raw):
   ans=[]
   for r0,amp,bend,ex in c:
    z=gf((bend if idx==2 else ex)*sign,5)
    threshold=(1 if raw else 3) if idx==3 else 2
    ix=find_peaks(z,height=threshold,distance=22,prominence=threshold*.65)[0]
    ans.append([int(j) for j in ix if 72<j<773 and amp[j]>(3 if raw else 12) and abs(r0[j]-54)<24])
   return ans
  c,o=peaks(clean,False),peaks(orig,True)
  for i,starts in enumerate(c):
   for j in range(len(c)-1,i+2,-1):
    for x in starts:
     for y in c[j]:
      if abs(y-x)<14 or abs(y-x)*scale*m['km']/(times[j]-times[i])>240:continue
      pts=[]
      for k in range(i,j+1):
       pred=x+(y-x)*(times[k]-times[i])/(times[j]-times[i])
       z=min(c[k],key=lambda q:abs(q-pred),default=-999)
       if abs(z-pred)>9:continue
       ref=min(o[k],key=lambda q:abs(q-z),default=-999)
       pts.append((k,z,ref if abs(ref-z)<=10 else None))
      if len(pts)<max(4,.75*(j-i+1)) or max(np.diff([q[0] for q in pts]))>2:continue
      matched=[q for q in pts if q[2]!=None]
      if len(matched)<max(3,len(pts)*.6):continue
      def fit(samples,col):
       tt=np.array([times[k] for k,_,_ in samples])
       xx=np.array([(100+scale*q[col])*geometry(times[q[0]])[1]*149597870.7*.00752/2939 for q in samples])
       v,inter=np.polyfit(tt,xx,1)
       return v,np.std(xx-v*tt)/np.sqrt(np.mean((tt-tt.mean())**2)*(len(tt)-2))
      v,se=fit(pts,1);vr,_=fit(matched,2)
      if v*vr<=0 or abs(v-vr)>max(18,.4*abs(v)) or abs(v)<2*se:continue
      choices.append((len(pts)+len(matched)*.5,kind,pts,v,vr,se))
 selected=[]
 for _,kind,pts,v,vr,se in sorted(choices,key=lambda q:-q[0]):
  if any(kind==typ and sum(any(k==l and abs(x-y)<22 for l,y,_ in old) for k,x,_ in pts)>=2 for typ,old in selected):continue
  selected.append((kind,pts))
  points=[]
  for k,x,ref in pts:
   xy=a*[w,h]+x*e+(clean[k,0,x]-54)*np.array([-e[1],e[0]])
   points.append([int(groups[k][0])+1,int(groups[k][-1])+1,*np.round(xy/[w,h],6),round(100+x*scale)])
  phase=geometry(np.mean([times[q[0]] for q in pts]))[3]
  tr=dict(id=tag+kind+str(len(selected)),pts=points,v=round(v,1),raw=round(vr,1),err=round(se,1),rad=round(v/np.sin(np.radians(phase)),1),matches=sum(q[2]!=None for q in pts))
  report['tracks'].append(tr)
  print(tr['id'],points[0][0],points[-1][1],points[0][-1],points[-1][-1],tr['v'],tr['raw'],tr['err'],flush=True)
Path('examples/features.json').write_text(json.dumps(data))
