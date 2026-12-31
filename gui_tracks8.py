from player import Player
import tkinter as tk
root=tk.Tk();root.withdraw()
p=Player(root,'examples','18')
total=0
for tag in ('18','12','20','21','28'):
 p.night.set(tag);p.load()
 for i,q in enumerate(p.active):
  p.pick.current(i+1);p.goto_feature();root.update()
  assert p.current+1==q['pts'][0][0]
  assert any(p.canvas.itemcget(k,'text')==q['id'] for k in p.canvas.find_all() if p.canvas.type(k)=='text')
  assert len(p.plot.find_all())>=len(q['pts'])+2
  total+=1
 print(tag,total,flush=True)
assert total==31
root.destroy()
