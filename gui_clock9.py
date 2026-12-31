from player import Player
import tkinter as tk,time
r=tk.Tk();r.withdraw()
p=Player(r,'examples','18')
p.pick.current(1);p.goto_feature()
p.flat.set(True);p.rate.set('1')
p.show(25);r.update()
times=[]
fn=p.show
def show(n):
 fn(n);times.append(time.monotonic())
 if len(times)>=7:p.pause();r.after(30,r.quit)
p.show=show;p.toggle();r.mainloop()
print('GUI intervals', [round(b-a,3) for a,b in zip(times,times[1:])])
assert min(b-a for a,b in zip(times,times[1:]))>=.98
r.destroy()
