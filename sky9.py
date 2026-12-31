from morph import *
data={}
for tag,m in json.loads(Path('examples/tracks.json').read_text(encoding='utf8')).items():
 for key,folder in [('swan','movie'),('clear','clean')]:
  vals=[]
  for i in range(m['total']):
   img=cv.imread(f'work/{folder}/{tag}-{i:03}.png',0)
   if i==0:
    h,w=img.shape
    a,b=np.array(m['axis'])*[w,h];u=(b-a)/np.linalg.norm(b-a)
    y,x=np.mgrid[8:h:16,8:w:16]
    keep=(abs((x-a[0])*u[1]-(y-a[1])*u[0])>75)&(np.hypot(x-a[0],y-a[1])>145)
    X,Y=x[keep]/w-.5,y[keep]/h-.5
    basis=np.stack([X*0+1,X,Y,X*X,Y*Y,X*Y],1)
   z=cv.blur(img,(9,9))[y[keep],x[keep]].astype(float)
   ok=z<np.percentile(z,95)
   for _ in range(4):
    p=np.linalg.lstsq(basis[ok],z[ok],rcond=None)[0]
    diff=z-basis@p
    ok=abs(diff)<max(2,3*np.median(abs(diff)))
   vals.append(p[1:])
  data[key+tag]=np.round(np.median(vals,axis=0),3).tolist()
  print(key,tag,data[key+tag],flush=True)
Path('examples/sky.json').write_text(json.dumps(data))
