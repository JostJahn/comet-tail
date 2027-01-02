from pathlib import Path
import numpy as np,json,datetime as dt
from acceleration import assess
q=next(q for q in json.loads(Path('examples/comparison.json').read_bytes())['18']['tracks'] if q['row'][0]=='18V2')
t,y=np.asarray(q['a']).T
print(list(zip(t.astype(int),np.round(y/1000,1))))
def test(t,y,X,Y):
 def fit(k):
    def mat(v):
        a=np.array([np.ones(len(v)),v-v.mean()+(v.mean()-t.mean())]).T
        return np.column_stack((a,np.maximum(0,v-k))) if k else a
    b=np.linalg.lstsq(mat(t),y,rcond=None)[0]
    return np.sum((mat(t)@b-y)**2),k,b,(mat(X)@b-Y)
 return fit(None),min(fit(k) for k in t[max(3,len(t)//4):min(len(t)-2,len(t)-len(t)//4)])
for N in (4,5,6,7,23):
 v=[]
 for g in np.array_split(np.arange(len(t)),N):
    idx=np.ones(len(t),bool);idx[g]=False
    a,b=test(t[idx],y[idx],t[g],y[g])
    v.append([b[1],b[2][1],sum(b[2][1:]),sum(a[3]**2),sum(b[3]**2)])
 v=np.array(v)
 print(N,'minmax',v[:,:3].min(0),v[:,:3].max(0),'RMSE',np.sqrt(v[:,3:].sum(0)/len(t)),'wins',sum(v[:,4]<v[:,3]))
print(q['model']['split'])
rng=np.random.default_rng(42)
f=np.polyval(np.polyfit(t,y,1),t)
base=test(t,y,t,y)
score=base[0][0]/base[1][0]
for L in (1,3,5):
 count=0
 for i in range(1500):
    idx=(rng.integers(len(t),size=((len(t)+L-1)//L,1))+np.arange(L)).flatten()[:len(t)]%len(t)
    a,b=test(t,f+(y-f)[idx],t,y)
    count+=a[0]/b[0]>=score
 print('bootstrap',L,count,1500,flush=True)
