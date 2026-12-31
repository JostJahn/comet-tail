from morph import *
data=json.loads(Path('examples/features.json').read_text())
widths={}
for tag,m in data.items():
 if not m['tracks']:continue
 code=Path('morph.py').read_text(encoding='utf-8-sig').split(' out=[]')[0].replace('700','820')
 exec(code+' return cube,w,h')
 c,w,h=analyze(tag)
 for q in m['tracks']:
  arr=[]
  for first,last,x,y,s in q['pts']:
   j=round((s-100)*np.hypot(w*.90,h*.80)/3348)
   v=gf(np.median(c[first-1:last,:,j-5:j+6],axis=(0,2)),3)
   k=26+np.argmax(v[26:83]);bg=np.median(np.r_[v[:10],v[-10:]])
   l=r=k
   while l>0 and v[l]>(bg+v[k])/2:l-=1
   while r<108 and v[r]>(bg+v[k])/2:r+=1
   arr.append(max(16,r-l))
  widths[q['id']]=int(np.ceil(np.percentile(arr,90)))
 print(tag,min(widths.values()),max(widths.values()),flush=True)
Path('examples/widths.json').write_text(json.dumps(widths))
