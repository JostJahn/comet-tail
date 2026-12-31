import numpy as np,cv2,json,datetime
from pathlib import Path
from scipy.ndimage import gaussian_filter
cv2.setNumThreads(1)
tag='18'
info=json.loads(Path('examples/tracks.json').read_text(encoding='utf8'))[tag]
a,b=np.array(info['axis'])
rows=json.loads(Path('examples/swan18.json').read_bytes())['frames']
t=np.array([(datetime.datetime.fromisoformat(r[0])-datetime.datetime.fromisoformat(rows[70][0])).total_seconds() for r in rows])
s=100+3*np.arange(1117)
z=np.load('work/clear18.npy')
p=np.polyfit(t[[i for i,j in info['pts']]],[100+3*j for i,j in info['pts']],1)
u=np.polyval(p,t)
for i in range(104):
 k=np.argmin(abs(s-u[i]))
 v=z[i,k-4:k+5]
 if np.any(v>=2):print(i+1,round(u[i]),round(np.nanmax(v),2))
def image(i):return cv2.imread(f'work/movie/18-{i:03}.png',0).astype('f')
im=image(70)
h,w=im.shape
def hp(x):return (x-cv2.GaussianBlur(x,(0,0),4))[:320,300:].copy()
print('stars',cv2.phaseCorrelate(hp(im),hp(image(79))), 'prediction', (b-a)*[w,h]*33/3348)
print(a,b,w,h)
for i,j in info['pts']:
 x,y=np.rint((a+(b-a)*3*j/3348)*[w,h]).astype(int)
 mask=cv2.imread(f'work/clean/18-{i:03}m.png',0)
 print(i+1,x,y,mask[y,x],round(mask[y-6:y+7,x-6:x+7].mean(),2))
