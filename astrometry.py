"""Read originals only. ASTAP updates a fresh, private FITS copy."""
from pathlib import Path
import tempfile,subprocess,os,shutil
import numpy as np
from PIL import Image,ImageOps

def solver():
    for name in ('astap_cli.exe','astap.exe'):
        for base in ('ProgramFiles','ProgramFiles(x86)','LOCALAPPDATA'):
            if os.environ.get(base):
                for sub in ('astap','Programs/astap'):
                    exe=Path(os.environ[base])/sub/name
                    if exe.is_file():return exe
        found=shutil.which(name,path=os.environ.get('PATH',''))
        if found and Path(found).resolve().parent!=Path.cwd():return Path(found)
    return None

def solution(h,shape):
    from astropy.wcs import WCS
    if not all(k in h for k in ('CTYPE1','CTYPE2','CRPIX1','CRPIX2','CRVAL1','CRVAL2')):return
    if not (all('CDELT'+i in h for i in '12') or all(any(f'CD{i}_{j}' in h for j in '12') for i in '12')):return
    try:
        w=WCS(h,naxis=2).celestial
        if not w.has_celestial or w.wcs.lng!=0:return
        scale=3600*np.sqrt(abs(np.linalg.det(w.pixel_scale_matrix)))
        if not 0<scale<3600:return
        y,x=shape
        p=np.array([[(x-1)/2,(y-1)/2],[0,0],[x-1,y-1]])
        sky=w.all_pix2world(p,0)
        if not np.isfinite(sky).all() or not np.allclose(p,w.all_world2pix(sky,0),atol=.1,rtol=0):return
        return w,scale,*sky[0]
    except Exception:return

def read_image(path):
    if path.suffix.lower() in ('.jpg','.jpeg'):
        with Image.open(path) as src:
            return np.asarray(ImageOps.exif_transpose(src).convert('L'))[::-1].copy(),None
    from astropy.io import fits
    with fits.open(path,memmap=False) as hdus:
        for hdu in hdus:
            if not hdu.is_image or not hdu.shape:continue
            a=np.squeeze(hdu.data)
            if a.ndim==3 and a.shape[0] in [3,4]:a=np.mean(a[:3],axis=0,dtype=np.float32)
            if a.ndim==2:return a,hdu.header.copy()
    raise ValueError('Kein zweidimensionales Bild gefunden.')

def prepare(path,exe,dest):
    from astropy.io import fits
    a,h=read_image(path)
    existing=solution(h,a.shape) if h is not None else None
    if existing:return existing,'WCS',path
    if not exe:raise RuntimeError('ASTAP fehlt. Keine Berechnung ohne gültige WCS-Lösung.')
    with tempfile.TemporaryDirectory(prefix='CometTail-') as td:
        tmp=Path(td)/'frame.fit'
        keep=fits.Header()
        if h is not None:
            for k in ('DATE-OBS','EXPTIME','RA','DEC','OBJCTRA','OBJCTDEC','FOCALLEN','XPIXSZ','YPIXSZ','XBINNING','YBINNING','FILTER','OBJECT'):
                if k in h:keep[k]=h[k]
        fits.writeto(tmp,a.astype('float32') if a.dtype.itemsize>2 else a,keep)
        fov=0
        if h is not None and h.get('FOCALLEN') and h.get('YPIXSZ'):
            try:fov=round(float(np.degrees(2*np.arctan(.0005*float(h['YPIXSZ'])*a.shape[0]/float(h['FOCALLEN'])))),6)
            except (TypeError,ValueError,ZeroDivisionError):pass
        proc=subprocess.run([str(exe),'-f',str(tmp),'-fov',str(fov),'-r','180','-update'],
            cwd=td,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0),timeout=900,
            stdout=subprocess.DEVNULL,stderr=subprocess.STDOUT)
        sol=solution(fits.getheader(tmp),a.shape)
        if proc.returncode or not sol:
            raise RuntimeError('Keine ASTAP-Lösung. Sternkatalog, Bildfeld und Sterne prüfen.')
        shutil.copyfile(tmp,dest)
        return sol,'ASTAP',dest

def preview(path):
    a,_=read_image(path)
    a=a[::-1]
    if path.suffix.lower() not in ('.jpg','.jpeg'):
        lo,hi=np.nanpercentile(a[::4,::4],[1,99.92])
        a=np.uint8(np.clip((a.astype('f')-lo)*255/max(hi-lo,1e-10),0,255))
    return Image.fromarray(a)
