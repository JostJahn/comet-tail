from tracking import *
from pathlib import Path
from acceleration import assess
import json
from series import fit
d=json.loads(Path('examples/comparison.json').read_bytes())['18']
m=json.loads(Path('examples/motion.json').read_bytes())['18V2']
q=next(q for q in d['tracks'] if q['row'][0]=='18V2')
for n in [2,3,5,7,9]:
 try:
    h,a,b=refine(q,d,m,n)
    pts=[[d['seconds'][i-1],x*d['factors'][i-1]] for i,_,_,_,x in h]
    v,se,line=fit(pts)
    z=assess(dict(a=pts,reverse=b,star=a))
    print(n,len(h),h[0][0],h[-1][0],v,se,z['ds'],z['split'],z['v1'],z['v2'])
 except Exception as e:print(e)

