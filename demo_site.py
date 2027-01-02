from pathlib import Path
import base64,json,hashlib,shutil
def demo():
 d=Path('examples')
 s=Path('demo17.html').read_text(encoding='utf8')
 for name,p in [('FIELD17','field18.png'),('CROP17','crop18.png')]:
    s=s.replace(name,'data:image/png;base64,'+base64.b64encode((d/p).read_bytes()).decode())
 r=json.loads((d/'comparison.json').read_bytes())['18']
 if 'seconds' not in r:r=json.loads(Path('work/movies17/18.json').read_bytes())
 m=json.loads((d/'motion.json').read_bytes())
 r['widths']=json.loads((d/'widths.json').read_bytes())
 r['widths']={k:r['widths'][k] for k in r['kinds']}
 s=s.replace('DATA17',json.dumps(r)).replace('MOTION17',json.dumps({k:m[k] for k in r['kinds']}))
 return s+Path('research17.html').read_text(encoding='utf8')
def extra(w):
 p=Path('examples/wcs18.json')
 dst=w/p.name
 shutil.copyfile(p,dst)
 h=Path('movies.sha256.json')
 checks=json.loads(h.read_bytes());checks[p.name]=hashlib.sha256(dst.read_bytes()).hexdigest();h.write_text(json.dumps(checks))
 return [p.name]
