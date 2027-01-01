"""Read originals only. ASTAP updates a fresh, private FITS copy."""
from pathlib import Path
import tempfile,subprocess,os,shutil
import numpy as np
import hashlib
from astap_windows import run_astap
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

def classification(h):
    if h is None:return None
    values=[str(h[k]).strip().upper() for k in ('IMAGETYP','FRAME','FRAMETYP','IMGTYPE','OBSTYPE') if h.get(k)]
    if not values:return None
    return all(v in ('LIGHT','LIGHT FRAME','LIGHTFRAME','SCIENCE','OBJECT') for v in values)

def image_class(path):
    if path.suffix.lower() in ('.jpg','.jpeg'):return None
    from astropy.io import fits
    with fits.open(path) as hdus:
        for hdu in hdus:
            if hdu.is_image and hdu.shape:
                return classification(hdu.header) if classification(hdu.header)!=None else classification(hdus[0].header)
    raise ValueError('Kein Bild')

def position(h):
    if h is None:return
    for a,b in [('RA','DEC'),('OBJCTRA','OBJCTDEC'),('CRVAL1','CRVAL2')]:
        try:
            def angle(value,hours):
                s=str(value).strip()
                parts=s.replace(':',' ').split()
                if len(parts)==1:return float(s)
                x,y,z=map(float,parts)
                return (-1 if s.startswith('-') else 1)*(abs(x)+y/60+z/3600)*(15 if hours else 1)
            ra,dec=angle(h[a],True),angle(h[b],False)
            if 0<=ra<=360 and -90<=dec<=90:return ra%360,dec
        except (ValueError,TypeError,KeyError):pass

def prepare(path,exe,dest,confirmed=False,cancel=None,notify=None,cache=None):
    from astropy.io import fits
    a,h=read_image(path)
    kind=classification(h)
    if kind is False:raise ValueError('Keine LIGHT-Aufnahme')
    existing=solution(h,a.shape) if h is not None else None
    if existing:return existing,'WCS',path
    if kind is None and not confirmed:raise ValueError('Bildtyp LIGHT nicht bestätigt.')
    with path.open('rb') as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
    directory=Path(cache) if cache else Path(os.environ.get('LOCALAPPDATA',Path.home()))/'CometTail'/'WCS'
    directory.mkdir(parents=True,exist_ok=True)
    stored=directory/(digest+'.hdr')
    with tempfile.TemporaryDirectory(prefix='CometTail-') as td:
        tmp=Path(td)/'frame.fit'
        keep=fits.Header()
        if h is not None:
            for k in ('DATE-AVG','TIMESYS','DATE-OBS','EXPTIME','RA','DEC','OBJCTRA','OBJCTDEC','FOCALLEN','XPIXSZ','YPIXSZ','XBINNING','YBINNING','FILTER','OBJECT'):
                if k in h:keep[k]=h[k]
        keep['IMAGETYP']='LIGHT'
        pixels=a.astype('float32') if a.dtype.itemsize>2 else a
        if stored.exists():
            try:
                saved=fits.Header.fromtextfile(stored)
                sol=solution(saved,a.shape)
                if sol:
                    keep.update(saved)
                    fits.writeto(dest,pixels,keep)
                    return sol,'WCS-Cache',dest
            except (OSError,ValueError):pass
        if not exe:raise RuntimeError('ASTAP fehlt. Keine Berechnung ohne gültige WCS-Lösung.')
        fov=0
        if h is not None and h.get('FOCALLEN') and h.get('YPIXSZ'):
            try:fov=round(float(np.degrees(2*np.arctan(.0005*float(h['YPIXSZ'])*a.shape[0]/float(h['FOCALLEN'])))),6)
            except (TypeError,ValueError,ZeroDivisionError):pass
        hint=position(h)
        for pos in ([hint,None] if hint is not None else [None]):
            tmp=Path(td)/('near.fit' if pos else 'blind.fit')
            fits.writeto(tmp,pixels,keep)
            args=[str(exe),'-f',str(tmp),'-fov',str(fov),'-r','1' if pos else '180','-update']
            if pos:args+=['-ra',str(pos[0]/15),'-spd',str(pos[1]+90)]
            try:
                rc=run_astap(args,td,120 if pos else 900,cancel,notify)
            except subprocess.TimeoutExpired:
                if pos:continue
                raise RuntimeError('Zeitlimit der blinden Suche erreicht.')
            sol=solution(fits.getheader(tmp),a.shape)
            if rc or not sol:continue
            partial=stored.with_suffix('.tmp')
            sol[0].to_header(relax=True).totextfile(partial,overwrite=True)
            partial.replace(stored)
            shutil.copyfile(tmp,dest)
            return sol,'ASTAP 1°' if pos else 'ASTAP blind',dest
        raise RuntimeError('Keine ASTAP-Lösung. Sternkatalog, Bildfeld und Sterne prüfen.')

def preview(path):
    a,_=read_image(path)
    a=a[::-1]
    if path.suffix.lower() not in ('.jpg','.jpeg'):
        lo,hi=np.nanpercentile(a[::4,::4],[1,99.92])
        a=np.uint8(np.clip((a.astype('f')-lo)*255/max(hi-lo,1e-10),0,255))
    return Image.fromarray(a)
