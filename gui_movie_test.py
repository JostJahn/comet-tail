from pathlib import Path
import tkinter as tk
from player import Player,NIGHTS
import time,io,json,base64,datetime
from PIL import Image
def run():
 root=tk.Tk()
 root.withdraw()
 folder=Path('examples')
 p=Player(root,folder,'28')
 root.update()
 for tag in ('28','12','18','20','21'):
  src=folder/('swan'+tag+'.json')
  if not src.exists():continue
  p.night.set(tag);p.load();root.update()
  meta=json.loads(Path('work/m'+tag+'.json').read_bytes())
  assert len(p.hits)==meta['support']
  assert len(p.rows)==meta['total']
  assert p.rows[-1][0]>p.rows[0][0]
  assert not p.canvas.find_withtag('candidate')
  for j in p.hits:
   p.next_hit()
   assert p.current==j and len(p.canvas.find_withtag('candidate'))==2
   p.toggle_marks()
   assert not p.canvas.find_withtag('candidate')
   p.toggle_marks()
   assert len(p.canvas.find_withtag('candidate'))==2
  p.step(1)
  p.show(0);p.toggle();root.after(800,root.quit);root.mainloop()
  p.pause()
  assert p.current>=1
  print('GUI OK',tag,len(p.rows),p.hits,flush=True)
 root.destroy()
if __name__=='__main__':run()
