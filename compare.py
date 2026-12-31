from pathlib import Path
import numpy as np, json, datetime as dt, csv
from statistics import median
root=Path('examples')
def data(name):
    return json.loads((root/(name+'.json')).read_bytes())
geo={}
for l in Path('work/geo8.txt').read_text().split('$$SOE')[1].split('$$EOE')[0].strip().splitlines():
    a=l.split(',')
    geo[dt.datetime.strptime(a[0].strip(),'%Y-%b-%d %H:%M')]=np.array([float(a[j]) for j in (5,9)])
out={}
rows=[]
hits=data('singles')
for day,night in data('features').items():
    dates=[dt.datetime.fromisoformat(r[0]) for r in data('swan'+day)['frames']]
    t=[(d-dates[0]).total_seconds() for d in dates]
    def geometry(s):
        u=dates[0]+dt.timedelta(seconds=s)
        h=u.replace(minute=0,second=0,microsecond=0)
        f=(u-h).total_seconds()/3600
        return geo[h]*(1-f)+geo[h+dt.timedelta(hours=1)]*f
    def point(s,x):
        return [s,float(x*geometry(s)[0]*149597870.7*.00752/2939)]
    out[day]=dict(start=dates[0].strftime('%H:%M:%S'),tracks=[])
    for f in night['tracks']:
        key=f['id']
        a=sorted(point(t[int(i)-1],p[-1]) for i,p in hits[key].items())
        b=[point(float(np.mean(t[i-1:j])),x) for i,j,_,_,x in f['pts']]
        n=len(a)
        def line(points,v):
            c=float(np.mean([y-v*x for x,y in points]))
            return [[x,c+v*x] for x in (points[0][0],points[-1][0])]
        v=err=rad=delta=None
        if n>=2:
            x,y=np.array(a).T
            v,c=map(float,np.polyfit(x,y,1))
            delta=v-f['v']
            if n>2:err=float(np.sqrt(np.sum((y-c-v*x)**2)/(n-2)/np.sum((x-x.mean())**2)))
            rad=float(v/np.sin(np.radians(geometry(float(x.mean()))[1])))
        r=[key,n,v,err,f['v'],f['err'],delta,rad,f['rad']]
        rows.append(r)
        out[day]['tracks'].append(dict(row=r,a=a,b=b,la=line(a,v) if v is not None else [],lb=line(b,f['v'])))
        print(key,n,*(round(i,2) if i!=None else '-' for i in [v,err,f['v'],delta]))
(root/'comparison.json').write_text(json.dumps(out,allow_nan=False))
with (root/'Vergleich.csv').open('w',encoding='utf-8-sig',newline='') as stream:
    writer=csv.writer(stream,delimiter=';')
    writer.writerow(['Spur','N']+[k+' [km/s]' for k in ['Einzel','SE Einzel','Gruppe','SE Gruppe','Differenz','Axial Einzel','Axial Gruppe']])
    for r in rows:writer.writerow(r[:2]+['' if x is None else format(x,'.3f').replace('.',',') for x in r[2:]])
d=[abs(r[6]) for r in rows if r[6]!=None]
print(len(d),median(d),max(d))
