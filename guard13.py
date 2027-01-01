from pathlib import Path
import tempfile,threading,subprocess,sys,os,time
import astap_windows as guard
from astrometry import *
import astrometry
import win32api,win32event,win32process,win32con
from astropy.io import fits
from unittest.mock import patch
print('Production mutex',guard.MUTEX,guard.existing_astap())
assert guard.MUTEX==r'Global\Codex.ASTAP.Solver.v1'
with tempfile.TemporaryDirectory() as td:
    import uuid
    guard.MUTEX='Local\\TestComet'+uuid.uuid4().hex
    guard.existing_astap=lambda:False
    td=Path(td)
    test=td/'test.py'
    test.write_text('''import sys,os,time,subprocess,win32api,win32process
from pathlib import Path
cpu=win32process.GetProcessAffinityMask(win32api.GetCurrentProcess())[0]
Path('cpu').write_text(str(cpu.bit_count()))
if len(sys.argv)>1:
    child=subprocess.Popen([sys.executable,'-c','import time;time.sleep(100)'])
    Path('child').write_text(str(child.pid))
    time.sleep(100)
''')
    a=[sys.executable,str(test)]
    lock=win32event.CreateMutex(None,True,guard.MUTEX)
    c=threading.Event()
    def blocked():
        try:guard.run_astap(a,td,180,c)
        except InterruptedError:return
    t=threading.Thread(target=blocked);t.start();time.sleep(1)
    assert not (td/'cpu').exists()
    c.set();t.join(15);assert not t.is_alive()
    win32event.ReleaseMutex(lock);lock.Close()
    assert guard.run_astap(a,td,180)==0
    assert 0<int((td/'cpu').read_text())<=2
    print('mutex, affinity OK',flush=True)
    try:guard.run_astap(a+['child'],td,25)
    except subprocess.TimeoutExpired:pass
    else:raise AssertionError
    child=int((td/'child').read_text())
    assert child not in win32process.EnumProcesses()
    print('timeout child OK')
    p=td/'image.fit'
    def fake(args,cwd,timeout,cancel,notify):
        if '-ra' in args:return 1
        path=args[args.index('-f')+1]
        with fits.open(path,mode='update') as hd:
            hd[0].header.update(dict(CTYPE1='RA---TAN',CTYPE2='DEC--TAN',CRPIX1=50.,CRPIX2=50.,CRVAL1=120.,CRVAL2=-18.,CDELT1=-.001,CDELT2=.001))
        return 0
    with patch.object(astrometry,'run_astap',side_effect=fake) as run:
        for kind in ['DARK','FLAT','BIAS','LIGHT']:
            fits.writeto(p,np.ones((100,100),'f'),fits.Header(dict(IMAGETYP=kind,RA=120,DEC=-18)),overwrite=True)
            assert image_class(p)==(kind=='LIGHT')
            if kind!='LIGHT':
                try:prepare(p,'fake.exe',td/'dest.fit',True,cache=td)
                except ValueError:pass
                else:raise AssertionError
        assert run.call_count==0
        assert prepare(p,'fake.exe',td/'dest.fit',True,cache=td)[1]=='ASTAP blind'
        assert [x.args[0][x.args[0].index('-r')+1] for x in run.call_args_list]==['1','180']
        assert prepare(p,None,td/'dest2.fit',True,cache=td)[1]=='WCS-Cache'
        print('LIGHT search cache OK')
