from pathlib import Path
import cv2 as cv,numpy as np,json
from scipy.ndimage import gaussian_filter1d as gf
cv.setNumThreads(1)
def analyze(tag):
 m=json.loads(Path('examples/tracks.json').read_text(encoding='utf8'))[tag]
 a,b=np.array(m['axis'])
 cube=[]
 for i in range(m['total']):
  im=cv.imread(f'work/clean/{tag}-{i:03}.png',0)
  h,w=im.shape
  d=(b-a)*[w,h];e=d/np.linalg.norm(d)
  v,x=np.mgrid[-54:55,0:700]
  xx,yy=a*[w,h]
  cube.append(cv.remap(im,(xx+x*e[0]-v*e[1]).astype('f'),(yy+x*e[1]+v*e[0]).astype('f'),cv.INTER_LINEAR))
 cube=np.array(cube)
 def ridge(c):
  y=gf(gf(np.median(c,0),4,axis=0),6,axis=1)
  r=np.argmax(y[26:83],0)+26
  amp=y[r,np.arange(700)]-(y[:10].mean(0)+y[-10:].mean(0))/2
  bend=r-(np.roll(r,35)+np.roll(r,-35))/2
  excess=amp-(np.roll(amp,35)+np.roll(amp,-35))/2
  return r,amp,bend,excess
 out=[]
 for i in range(0,len(cube)-4,5):
  r,amp,bend,ex=ridge(cube[i:i+5])
  if tag=='18' and i>=50:print(i+1,[(k,round(amp[k]),round(bend[k],1),round(ex[k])) for k in (160,175,190,205)])
  out.append([r,amp,bend,ex])
 np.save('work/morph'+tag,np.array(out))
if __name__=='__main__':analyze('18')
