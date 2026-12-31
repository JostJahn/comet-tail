import requests,pathlib
for url in ['https://omniweb.gsfc.nasa.gov/pub/data/omni/low_res_omni/omni2_2025.dat','https://spdf.gsfc.nasa.gov/pub/data/omni/low_res_omni/omni2_2025.dat','https://cdaweb.gsfc.nasa.gov/pub/data/omni/low_res_omni/omni2_2025.dat']:
 try:
  r=requests.get(url,timeout=25);print(r.status_code,len(r.content),r.text[:130],flush=True)
  if r.text.strip().startswith('2025'):pathlib.Path('work/omni25.dat').write_bytes(r.content);break
 except Exception as e: print(str(e)[:80])
