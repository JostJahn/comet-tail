from pathlib import Path
import numpy as np, cv2 as cv, json,datetime, warnings
from track_swan import best,profiles,peaks
def test(tag):
 f=json.loads(Path('examples/frames.json').read_text())[tag]
 m=json.loads(Path(f'work/m{tag}.json').read_text())
 km=m['km']
 x0,y0,x1,y1=f['box']
 cx,cy=f['center']
 raw=json.loads(Path(f'examples/swan{tag}.json').read_bytes())
 ts=[datetime.datetime.fromisoformat(r[0]) for r in raw['frames']]
 t=np.array([(z-ts[0]).total_seconds() for z in ts])
 n=len(t)
 w,h=raw['width'],raw['height']
 del raw
 a=np.load(f'work/strip{tag}.npy',mmap_mode='r')
 j=np.arange(a.shape[2])
 s=100+3*j
 index=np.clip(np.rint(m['off']+m['slope']*j).astype(int),36,197)
 ang=np.deg2rad(-23)
 masks=np.array([cv.imread(f'work/clean/{tag}-{i:03}m.png',0) for i in range(n)])
 answer={}
 for name,offset,radius in [('left',-42,0),('right',42,0),('wide',0,2)]:
    row=index+offset+np.arange(-35,36)[:,None]
    inside=(row>=0)&(row<a.shape[1])
    row=row.clip(0,a.shape[1]-1)
    cross=-350+3*row
    x=(cx-x0+s*np.cos(ang)-cross*np.sin(ang)+.5)/(x1-x0)
    y=(cy-y0+s*np.sin(ang)+cross*np.cos(ang)+.5)/(y1-y0)
    cube=np.array([v[row,j] for v in a],dtype='f')
    cube[:,~inside]=np.nan
    xp,yp=(x*w).astype(int).clip(0,w-1),(y*h).astype(int).clip(0,h-1)
    for i,mask in enumerate(masks):
        if radius:mask=cv.dilate(mask,cv.getStructuringElement(cv.MORPH_ELLIPSE,(5,5)))
        cube[i][mask[yp,xp]>0]=np.nan
    with warnings.catch_warnings():
        warnings.filterwarnings('ignore',message='All-NaN slice encountered')
        p=peaks(*profiles(cube))
    ans=best(p,t,km)
    answer[name]=ans
    print(tag,name,ans,flush=True)
 Path('work/ctrl'+tag+'.json').write_text(json.dumps(answer))
if __name__=='__main__':
 for tag in ('18','12','20','21','28'):test(tag)
