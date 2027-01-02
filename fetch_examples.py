"""Optional pre-build step for a fresh checkout. Run explicitly, not from the GUI."""
import hashlib
import json
from pathlib import Path
from urllib.request import urlopen

def fetch():
    root=Path(__file__).resolve().parent
    expected=json.loads((root/'movies.sha256.json').read_text(encoding='ascii'))
    for name in expected:
        dest=root/'examples'/name
        if dest.exists():
            local=dest.read_bytes()
            # The website separates frames by a newline for streaming. Normalize
            # local JSON before comparing data from a development build.
            if hashlib.sha256(local).hexdigest()!=expected[name]:
                v=json.loads(local)
                head='{"width":%d,"height":%d,"frames":[\n'%(v['width'],v['height'])
                lines=',\n'.join(json.dumps(row,separators=(',',':')) for row in v['frames'])
                if hashlib.sha256((head+lines+'\n]}\n').encode()).hexdigest()!=expected[name]:
                    raise ValueError(f'Unexpected file version for {name}')
            print(name,'verified local copy')
            continue
        with urlopen('https://www.jostjahn.de/amrum-software/CometModel/'+name,timeout=180) as source:
            data=source.read()
        if hashlib.sha256(data).hexdigest()!=expected[name]:
            raise ValueError(f'Unexpected file version for {name}')
        with dest.open('xb') as f:
            f.write(data)
        print(name,'verified')

    # Only the September 18 demo has a hosted WCS movie. Rebuild the other
    # display variants locally from the calibrated, archived sky offsets.
    from tracking import clean_frames
    from PIL import Image
    import io,base64,numpy as np
    examples=root/'examples'
    for tag,d in json.loads((examples/'comparison.json').read_bytes()).items():
        target=examples/f'wcs{tag}.json'
        if target.exists():continue
        frames=json.loads((examples/f'swan{tag}.json').read_bytes())['frames']
        images=[Image.open(io.BytesIO(base64.b64decode(x[2]))).convert('L') for x in frames]
        w,h=images[0].size
        _,_,dx,dy=d['axes'][0]
        xy=np.array(d['skyOffsets'])@np.array([[dx*w,dy*h],[-dy*h,dx*w]])
        blobs=[]
        for i,im in enumerate(clean_frames(images,xy)):
            b=io.BytesIO();im.save(b,'PNG',compress_level=2)
            blobs.append([frames[i][0],None,base64.b64encode(b.getvalue()).decode()])
        target.write_text(json.dumps(dict(frames=blobs),separators=(',',':')),encoding='utf8')

if __name__=='__main__':
    fetch()
