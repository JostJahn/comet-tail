from player import Player
import tkinter as tk
root=tk.Tk();root.withdraw()
p=Player(root,'examples','18')
total=0
for tag in ('18','12','20','21','28'):
 p.night.set(tag);p.load()
 p.flat.set(True);p.show(0);root.update()
 assert p.surface is not None
 p.switch();root.update();p.show(1)
 p.flat.set(False)
 for i,q in enumerate(p.active):
  p.pick.current(i+1);p.goto_feature();root.update()
  assert p.current+1==q['pts'][0][0]
  assert any(p.canvas.itemcget(k,'text')=='≈'+q['id'] for k in p.canvas.find_all() if p.canvas.type(k)=='text')
  assert len(p.plot.find_all())>=len(q['pts'])+2
  p.only.set(True);p.set_levels(110,90,12);p.show(0)
  p.only.set(False);p.set_levels(155,115,0)
  total+=1
 print(tag,total,flush=True)
assert total==31
root.destroy()
