"""Frame-accurate playback of SWAN detector cutouts, without analysis overlays baked in."""
import json
import tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path

NIGHTS = ('12', '18', '20', '21', '28')


class Player:
    def __init__(self, parent, folder, tag):
        self.folder = Path(folder)
        self.w = w = tk.Toplevel(parent)
        w.title('Comet Tail 0.3.0 · Zeitraffer · X09')
        w.configure(background='#081e38')
        w.columnconfigure(0, weight=1)
        w.rowconfigure(1, weight=1)
        self.night = tk.StringVar(w,tag)
        self.mark = tk.BooleanVar(w,True)
        self.rate = tk.StringVar(w,'5')
        self.busy = False
        self.job = None
        self.current = 0
        self.rows = []
        top = ttk.Frame(w,padding=7)
        top.grid(row=0,column=0,sticky='ew')
        ttk.Label(top,text='SWAN · September 2025').pack(side='left')
        box=ttk.Combobox(top,textvariable=self.night,state='readonly',values=NIGHTS,width=4)
        box.pack(side='left',padx=8)
        box.bind('<<ComboboxSelected>>',lambda e:self.load())
        self.counter=ttk.Label(top)
        self.counter.pack(side='right')
        self.canvas = tk.Canvas(w,width=960,height=536,highlightthickness=0,bg='#081e38')
        self.canvas.grid(row=1,column=0,sticky='nsew')
        self.canvas.bind('<Configure>',lambda e:self.paint())
        self.canvas.bind('<Button-1>',lambda e:self.toggle())
        bottom=ttk.Frame(w,padding=8)
        bottom.grid(row=2,column=0,sticky='ew')
        self.seek=tk.Scale(bottom,orient='horizontal',from_=1,to=2,showvalue=False,
                           highlightthickness=0,resolution=1)
        self.seek.pack(fill='x')
        self.seek.bind('<ButtonPress-1>',lambda e:self.pause())
        self.seek.bind('<B1-Motion>',lambda e:self.w.after_idle(self.scrub))
        self.seek.bind('<ButtonRelease-1>',lambda e:self.w.after_idle(self.scrub))
        bar=ttk.Frame(bottom)
        bar.pack(fill='x',pady=4)
        for label,fn in [('Zurück',lambda:self.step(-1)),('Start',self.toggle),
                         ('Weiter',lambda:self.step(1)),('Nächster Treffer',self.next_hit)]:
            control=ttk.Button(bar,text=label,command=fn)
            control.pack(side='left',padx=2)
            if label=='Start': self.play=control
        ttk.Combobox(bar,state='readonly',values=('1','2','5','10','15'),width=4,
                     textvariable=self.rate).pack(side='left',padx=4)
        ttk.Label(bar,text='Bilder/s').pack(side='left')
        ttk.Checkbutton(bar,text='Kandidaten markieren',variable=self.mark,
                        command=self.paint).pack(side='left',padx=6)
        self.hint=ttk.Label(bottom,wraplength=730,justify='left')
        self.hint.pack(anchor='w',pady=4)
        ttk.Label(bottom,text='Ring = auffällige Einzelmessung. Keine bestätigte Knotenbahn.  '
                    'Pfeiltasten für Einzelbilder, K für Treffer, M für Markierung.',wraplength=730).pack(anchor='w')
        w.geometry(f"{min(1000,w.winfo_screenwidth()-60)}x{min(765,w.winfo_screenheight()-95)}")
        w.minsize(630,430)
        w.bind('<Left>',lambda e:self.step(-1))
        w.bind('<Right>',lambda e:self.step(1))
        w.bind('<k>',lambda e:self.next_hit())
        w.bind('<m>',lambda e:self.toggle_marks())
        w.bind('<Escape>',lambda e:w.destroy())
        w.bind('<Destroy>',self.cleanup)
        self.load()

    def cleanup(self,event):
        if event.widget==self.w:
            if self.job is not None:self.w.after_cancel(self.job)
            self.rows=[]

    def toggle_marks(self):
        self.mark.set(not self.mark.get())
        self.paint()

    def load(self):
        self.pause()
        self.hits=[]
        self.rows=[]
        self.play.configure(state='disabled')
        self.canvas.delete('all')
        self.hint.config(text='Lade Einzelbilder …')
        self.w.update_idletasks()
        try:
            self.rows=json.loads((self.folder/f'swan{self.night.get()}.json').read_bytes())['frames']
        except (OSError,ValueError,KeyError) as err:
            self.hint.config(text='Bildserie nicht verfügbar.')
            messagebox.showerror('Comet Tail',str(err),parent=self.w)
            return
        self.play.configure(state="normal")
        self.hits=[i for i,row in enumerate(self.rows) if row[1] is not None]
        self.seek.configure(to=len(self.rows))
        self.show(0)

    def scrub(self):
        if self.rows and not self.busy:self.show(self.seek.get()-1)

    def paint(self):
        if not self.rows or not hasattr(self,'photo'):return
        c=self.canvas
        c.delete('all')
        w,h=c.winfo_width(),c.winfo_height()
        img=self.photo
        if w>10 and (w<img.width() or h<img.height()):
            img=img.subsample(2)
        self.display=img
        x,y=(w-img.width())//2,(h-img.height())//2
        c.create_image(x,y,anchor='nw',image=img)
        pos=self.rows[self.current][1]
        if self.mark.get() and pos:
            px,py=x+pos[0]*img.width(),y+pos[1]*img.height()
            for color,stroke in [('#081e38',4),('#ffd65b',2)]:
                c.create_oval(px-12,py-12,px+12,py+12,outline=color,width=stroke,tags='candidate')

    def show(self,i):
        if not self.rows:return
        self.current=i%len(self.rows)
        utc,mark,blob=self.rows[self.current]
        self.photo=tk.PhotoImage(master=self.w,data=blob,format='png')
        self.seek.set(self.current+1)
        self.counter.config(text=f"Bild {self.current+1}/{len(self.rows)}   {utc[8:10]}.09. {utc[11:]} UTC")
        label=(f'Kandidat bei {mark[2]} Pixeln Kernabstand' if mark else 'Kein Treffer im aktuellen Bild')
        self.hint.config(text=f'{label}   ·   {len(self.hits)} Treffer in dieser Nacht')
        self.paint()

    def pause(self):
        if self.job is not None:self.w.after_cancel(self.job)
        self.busy=False
        self.job=None
        self.play.config(text='Start')

    def tick(self):
        self.job=None
        if not self.busy:return
        self.show(self.current+1)
        self.job=self.w.after(round(1000/int(self.rate.get())),self.tick)

    def toggle(self):
        if self.busy:self.pause()
        elif self.rows:
            self.busy=True
            self.play.config(text='Pause')
            self.job=self.w.after(round(1000/int(self.rate.get())),self.tick)

    def step(self,d):
        self.pause()
        self.show(self.current+d)
        return 'break'

    def next_hit(self):
        self.pause()
        if self.hits:self.show(next((k for k in self.hits if k>self.current),self.hits[0]))
