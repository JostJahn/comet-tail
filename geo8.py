import requests
from pathlib import Path
params=dict(COMMAND='90004945',CENTER='X09',START_TIME='2025-09-12 23:00',STOP_TIME='2025-09-29 01:00',STEP_SIZE='1 h',QUANTITIES='19,20,23,24,27',CSV_FORMAT='YES',OBJ_DATA='NO')
r=requests.get('https://ssd.jpl.nasa.gov/api/horizons.api',params=dict(format='text',**{k:"'"+v+"'" for k,v in params.items()}),timeout=45)
Path('work/geo8.txt').write_text(r.text)
print(r.text[:350],r.text.split('$$SOE')[0][-350:],r.text.split('$$SOE')[-1][:160])
print(Path('work/omni25.dat').read_text().splitlines()[6200])
