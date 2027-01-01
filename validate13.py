from pathlib import Path
import numpy as np
from PIL import Image
from astropy.io import fits
from astrometry import solution
from series import analyze,export
from datetime import datetime,timedelta
def test(jpg=False,signal=True):
 d=Path('work')/('verified13'+str(jpg)+str(signal));d.mkdir(exist_ok=True)
 frames=[]
 rng=np.random.default_rng(433)
 y,x=np.ogrid[:480,:960];x=x-65;y=y-236
 for i in range(25):
    z=x-210-6*i
    curve=10*np.exp(-.5*(z/13)**2) if signal else 0
    enhancement=35*np.exp(-.5*((z-230)/15)**2) if signal else 0
    v=25+150*np.exp(-(x*x+y*y)/320)+(21+enhancement)*np.exp(-.5*((y-curve)/7)**2)*(x>0)+rng.normal(0,2,(480,960))
    for j in range(21):
        u=(j*181+i*2)%950
        v[(j*89)%450:(j*89)%450+3,u:u+3]+=120
    a=np.uint8(np.clip(v,0,255))
    h=fits.Header(dict(CTYPE1='RA---TAN',CTYPE2='DEC--TAN',CRPIX1=480.,CRPIX2=240.,CRVAL1=134.,CRVAL2=-18.,CDELT1=-1/3600,CDELT2=1/3600,EXPTIME=10,DATE_OBS=''))
    h['DATE-OBS']=(datetime(2025,9,18)+timedelta(seconds=i*30)).isoformat()
    p=d/(str(i)+('.jpg' if jpg else '.fits'))
    if jpg:Image.fromarray(a).save(p,quality=97)
    else:fits.writeto(p,a[::-1],h,overwrite=True)
    frames.append((p,solution(h,a.shape),'TEST',p))
 opt=dict(delta='0.5',sun='0.8',alpha='60',wind='400')
 if jpg:opt.update(first='2025-09-18T00:00:05',step='30')
 r=analyze(frames,opt,d,lambda j,n,p:print(j,p,flush=True) if j%12==0 else None)
 print(r['info'],[q['row'][:6] for q in r['tracks']],flush=True)
 export(r,d/'test.csv')
 return r
if __name__=='__main__':
 for a,b in [(False,True),(True,True),(False,False)]:
    result=test(a,b)
    if not b:
        assert not result['tracks']
        continue
    assert len(result['tracks'])==2
    for q in result['tracks']:
        k,n,v,se,g,sg,d,ax,ag=q['row']
        assert abs(v-72.53)<1 and abs(g-72.53)<5 and abs(d-v+g)<1e-8
        assert np.isclose(ax,v/np.sin(np.pi/3))
        assert np.isclose(g,np.diff(np.array(q['lb']),axis=0)[0,1]/(q['lb'][1][0]-q['lb'][0][0]))
 print('OK')
