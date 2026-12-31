from morph import *
from datetime import datetime
import base64
src=Path('morph.py').read_text(encoding='utf-8-sig').split("if __name__")[0]
exec(src.replace("f'work/clean/","f'work/movie/").replace("np.save('work/morph","np.save('work/orig"))
analyze('18')
d=json.loads(Path('examples/tracks.json').read_text(encoding='utf8'))['18']
a,b=np.array(d['axis']);a=a*[960,472];delta=b*[960,472]-a
scale=3348/np.linalg.norm(delta);u=delta/np.linalg.norm(delta)
raw=json.loads(Path('examples/swan18.json').read_bytes())['frames']
t=np.array([datetime.fromisoformat(x[0]).timestamp() for x in raw])
res={}
for name in ['morph','orig']:
 data=np.load('work/'+name+'18.npy')
 for kind,start,lo,hi in [('Bogen',55,225,321),('Licht',45,145,230)]:
  pts=[]
  for i in range(start,100,5):
   r,amp,bend,ex=data[i//5]
   z=gf(bend if kind=='Bogen' else ex,5)
   j=lo+np.argmax(z[lo:hi])
   xy=a+j*u+(r[j]-54)*np.array([-u[1],u[0]])
   pts.append([i+1,round(float(xy[0]),2),round(float(xy[1]),2),round(float(100+j*scale)),round(float(z[j]),2)])
  x=t[start+2:100:5];y=np.array(pts)[:,3]
  print(name,kind,y,np.polyfit(x-x[0],y,1)[0]*d['km'],x[-1]-x[0])
  res[name+kind]=pts
Path('examples/bends.json').write_text(json.dumps(res))
