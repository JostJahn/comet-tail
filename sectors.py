from pathlib import Path
import numpy as np, csv
from astropy.io import fits
from scipy.ndimage import gaussian_filter
from datetime import datetime,timedelta
from PIL import Image
import argparse
parser=argparse.ArgumentParser(description="Experimental sector analysis of one chronological FITS series")
parser.add_argument("source",type=Path)
parser.add_argument("output",type=Path)
parser.add_argument("x",type=int)
parser.add_argument("y",type=int)
args=parser.parse_args()
paths=sorted(args.source.glob("*.fits"))
if len(paths)<3:
    parser.error("Supply at least three .fits images")
args.output.mkdir(parents=True,exist_ok=False)
y,x=np.mgrid[-220:221,-220:221]
r=np.hypot(y,x).astype(int)
angle=np.degrees(np.arctan2(y,x))%360
def reduce_series(paths,u,v):
 key="series"
 previous=None
 print(key,len(paths),flush=True)
 chunks=[]
 with open(args.output/'series.csv','w',newline='') as stream:
  write=csv.writer(stream)
  write.writerow(['mid','x','y','peak','contrast','file'])
  for path in paths:
   with fits.open(path,memmap=False) as hd:
    h=hd[0].header
    stamp=datetime.fromisoformat(h['DATE-OBS'])+timedelta(seconds=h['EXPTIME']/2)
    a=hd[0].data[v-330:v+331,u-330:u+331].astype('f')
   if a.shape!=(661,661) or not np.isfinite(a).all():
    raise ValueError(f"Invalid crop in {path}")
   if previous is not None and stamp<=previous:
    raise ValueError("Provide files in strictly increasing time order by filename")
   previous=stamp
   z=gaussian_filter(a[250:411,250:411],6)
   j,i=np.unravel_index(z.argmax(),z.shape)
   u+=i-80;v+=j-80
   b=a[j+30:j+471,i+30:i+471]
   bg=np.median(b[r>200])
   amp=np.median(b[r<8])-bg
   write.writerow([stamp,u,v,b.max(),amp,path.name])
   chunks.append((b-bg)/max(1,amp))
 if not chunks: return
 for idx,group in enumerate(np.array_split(chunks,3)):
  stack=np.median(group,axis=0)
  profile=np.array([np.median(stack[r==i]) for i in range(r.max()+1)])
  diff=stack-profile[r]
  Image.fromarray(np.uint8(np.clip(100+40*np.arcsinh(diff*500),0,255))).save(args.output/f'{key}{idx}.png')
  for lo,hi in [(40,90),(90,175)]:
   mask=(r>=lo)&(r<hi)
   p=[np.median(diff[mask&(angle>=k)&(angle<k+5)]) for k in range(0,360,5)]
   print(key,idx,lo,np.argmax(p)*5+2.5,round(max(p),5),flush=True)

reduce_series(paths,args.x,args.y)
