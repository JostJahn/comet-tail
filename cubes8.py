from morph import *
for tag in ('18','12','20','21','28'):
 for src in ('clean','movie'):
  code=Path('morph.py').read_text(encoding='utf-8-sig').split(' out=[]')[0].replace('work/clean/',f'work/{src}/').replace('700','820')
  exec(code+' return cube,ridge')
  c,r=analyze(tag)
  groups=np.array_split(c,round(len(c)/5))
  out=np.array([r(g) for g in groups])
  np.save('work/'+src+tag+'g',out)
  print(tag,src,out.shape,flush=True)
