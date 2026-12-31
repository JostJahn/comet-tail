"""Remove compact sources in the screen images. Keep a separate exclusion mask for the FITS analysis."""
import cv2 as cv, numpy as np, json
from pathlib import Path
cv.setNumThreads(1)
root=Path('work/clean')
root.mkdir(exist_ok=True)
def blur(a,r):
    return cv.GaussianBlur(a,(0,0),r)
def suppress(a,x,y):
    # Detect compact sources at two scales and expand bright cores into their wings.
    fine=blur(a,.8)
    noise=max(1.,np.median(np.abs((a-fine)[::3,::3]))*1.4826)
    broad=blur(a,4)
    d=fine-broad
    tiny=(a-fine>5*noise)|(d>max(3.,2.05*noise))
    bright=(d>max(12.,6*noise))|(blur(a,2)-blur(a,8)>max(8.,4*noise))
    def grow(m,n):
        return cv.dilate(m.astype('uint8'),cv.getStructuringElement(cv.MORPH_ELLIPSE,(n,n)))
    mask=grow(tiny,5)|grow(bright,13)|grow(d>65,23)
    cv.circle(mask,(round(x),round(y)),25,0,-1)
    # Spatial replacement is only for viewing. No replacement pixels enter measurement.
    a8=cv.inpaint(a.astype('uint8'),mask,3,cv.INPAINT_NS)
    b=blur(a8.astype('f'),1.8)
    med=np.median(b[::4,::4])
    view=np.clip(53+70*np.arcsinh((b-med)/13),0,255).astype('uint8')
    return mask,view
def main():
    info=json.loads(Path('examples/frames.json').read_text(encoding='utf8'))
    for tag in ('18','12','20','21','28'):
        f=info[tag]
        x0,y0,x1,y1=f['box']
        cx,cy=f['center']
        pct=[]
        for i in range(f['total']):
            prefix=f'{tag}-{i:03}'
            a=cv.imread(f'work/movie/{prefix}.png',0).astype('f')
            h,w=a.shape
            mask,b=suppress(a,(cx-x0)*w/(x1-x0),(cy-y0)*h/(y1-y0))
            assert cv.imwrite(str(root/(prefix+'.png')),b,[cv.IMWRITE_PNG_COMPRESSION,3])
            assert cv.imwrite(str(root/(prefix+'m.png')),mask,[cv.IMWRITE_PNG_COMPRESSION,3])
            pct.append(mask.mean())
        print(tag, f['total'],np.percentile(pct,[0,50,100]),flush=True)
if __name__=='__main__':main()
