from pathlib import Path
import json,numpy as np
from PIL import Image
def read(n):return Path(n).read_text(encoding='utf-8-sig')
def write(n,s):Path(n).write_text(s,encoding='utf8')
def assets():
 data=json.loads(read('examples/tracks.json'))
 for tag,a in data.items():
    ctrl=json.loads(read('work/ctrl'+tag+'.json'))
    a['checks']=ctrl
    if not a['pts']:continue
    lo=600 if tag=='18' else 100
    hi=lo+300
    i=a['pts'][0][0]-2
    k=a['pts'][-1][0]+3
    a['focus']=[lo,hi,i,k]
    for key,source in [('clear','clear'),('swan','val')]:
        z=np.load('work/'+source+tag+'.npy')[i:k]
        xx=np.rint((np.linspace(lo,hi,576)-100)/3).astype(int)
        g=np.clip(np.nan_to_num(z[:,xx])*34+96,0,255).astype('uint8')
        img=np.repeat(g[...,None],3,axis=-1)
        img[~np.isfinite(z[:,xx])]=[20,53,79]
        Image.fromarray(img).resize((576,144),Image.Resampling.NEAREST).save('examples/detail-'+key+tag+'.png')
    a['description']+=(' Die größere Sternmaske bevorzugt einen früheren Abschnitt.' if tag=='18' else ' Die Spur liegt nahe der Koma und verschwindet bei größerer Sternmaske.')
 write('examples/tracks.json',json.dumps(data,ensure_ascii=False,indent=2))
if __name__=='__main__':assets()
