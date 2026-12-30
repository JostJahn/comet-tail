"""Optional pre-build step for a fresh checkout. Run explicitly, not from the GUI."""
import hashlib
import json
from pathlib import Path
from urllib.request import urlopen

def fetch():
    root=Path(__file__).resolve().parent
    expected=json.loads((root/'movies.sha256.json').read_text(encoding='ascii'))
    for tag in ('12','18','20','21','28'):
        name='swan'+tag+'.json'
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

if __name__=='__main__':
    fetch()
