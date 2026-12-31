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
        w.title('Comet Tail 0.7.0 · Zeitraffer · X09')
        w.configure(background='#081e38')
        w.columnconfigure(0, weight=1)
        w.rowconfigure(2, weight=1)
        self.night = tk.StringVar(w,tag)
        self.mark = tk.BooleanVar(w,False)
        self.clean=tk.BooleanVar(w,False)
        self.target=None
        self.meta=json.loads((self.folder/'tracks.json').read_text(encoding='utf8'))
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
        ttk.Checkbutton(top,text='Sterne reduzieren',variable=self.clean,command=self.change).pack(side='left')
        self.focused=False
        self.detail=ttk.Button(top,text='Spur vergrößern',command=self.focus_track)
        self.detail.pack(side='left',padx=5)
        self.sky=json.loads((self.folder/'sky.json').read_text())
        self.widths=json.loads((self.folder/'widths.json').read_text())
        self.flat=tk.BooleanVar(w,False)
        self.catalog=json.loads((self.folder/'features.json').read_text())
        self.active=[]
        self.bends=json.loads((self.folder/'bends.json').read_text())
        self.lens=tk.BooleanVar(w,False)
        self.drawshape=tk.BooleanVar(w,True)
        self.counter=ttk.Label(top)
        self.counter.pack(side='right')
        self.motion=json.loads((self.folder/'motion.json').read_text())
        self.only=tk.BooleanVar(w,False)
        self.controls=[]
        self.adjust_job=None
        strip=ttk.Frame(w,padding=(6,1))
        strip.grid(row=1,column=0,sticky='ew')
        for label,lo,hi,value in [('Kontrast',50,300,155),('Gamma',30,250,115),('Helligkeit',-80,80,0)]:
            v=tk.IntVar(w,value)
            self.controls.append(v)
            title=ttk.Label(strip,text=label)
            title.pack(side='left')
            bar=ttk.Scale(strip,variable=v,from_=lo,to=hi,length=84)
            bar.pack(side='left',fill='x',expand=True)
            def refresh(x,title=title,label=label):
                title.config(text=label+' '+(str(round(float(x))) if label=='Helligkeit' else f'{float(x)/100:.2f}'))
                self.adjust()
            bar.config(command=refresh)
            v.trace_add('write',lambda *args,v=v,fn=refresh:fn(v.get()))
            title.config(text=label+' '+(str(value) if label=='Helligkeit' else f'{value/100:.2f}'))
        ttk.Button(strip,text='Neutral',command=lambda:self.set_levels(100,100,0)).pack(side='left')
        ttk.Button(strip,text='Schweif',command=lambda:self.set_levels(155,115,0)).pack(side='left')
        ttk.Checkbutton(strip,text='Nur Messungen',variable=self.only,command=lambda:self.show(self.current)).pack(side='left')
        self.canvas = tk.Canvas(w,width=960,height=536,highlightthickness=0,bg='#081e38')
        self.canvas.grid(row=2,column=0,sticky='nsew')
        self.canvas.bind('<Configure>',lambda e:self.paint())
        self.canvas.bind('<Button-1>',lambda e:self.toggle())
        bottom=ttk.Frame(w,padding=8)
        bottom.grid(row=3,column=0,sticky='ew')
        tools=ttk.Frame(bottom)
        tools.pack(fill='x')
        ttk.Checkbutton(tools,text='Bildlupe 4×',variable=self.lens,command=self.paint).pack(side='left')
        ttk.Checkbutton(tools,text='Knick und Aufhellung',variable=self.drawshape,command=self.paint).pack(side='left')
        ttk.Button(tools,text='18.09. · Knick ab Bild 56',command=self.bend).pack(side='left')
        self.pick=ttk.Combobox(tools,state='readonly',width=10)
        self.pick.pack(side='left')
        self.pick.bind('<<ComboboxSelected>>',lambda e:self.goto_feature())
        ttk.Button(tools,text='CSV',command=self.export_features).pack(side='left')
        ttk.Checkbutton(bottom,text='Vignettierung ausgleichen · geschätzter Himmelshintergrund',variable=self.flat,command=lambda:self.show(self.current)).pack(anchor='w')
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
            if label=='Nächster Treffer': self.jump=control
        ttk.Combobox(bar,state='readonly',values=('1','2','5','10','15'),width=4,
                     textvariable=self.rate).pack(side='left',padx=4)
        ttk.Label(bar,text='Bilder/s').pack(side='left')
        ttk.Checkbutton(bar,text='Alttreffer',variable=self.mark,
                        command=self.paint).pack(side='left',padx=6)
        self.plot=tk.Canvas(bottom,width=576,height=144,highlightthickness=0,bg='#102e48',cursor='crosshair')
        self.plot.pack()
        self.plot.bind('<Button-1>',self.locate)
        axis=tk.Canvas(bottom,width=576,height=21,highlightthickness=0,bg='#102e48')
        axis.pack()
        self.axis=axis
        ttk.Label(bottom,text='Zeit ↓ · Eine Zeile pro Foto. Abstand vom Kopf → · Eine helle Spur nach rechts unten läuft auswärts. Ein Klick zeigt das Foto und den Ort. Blau = Messlücke.',wraplength=600).pack()
        self.summary=ttk.Label(bottom,wraplength=720,justify='left')
        self.summary.pack(anchor='w')
        bottom.bind('<Configure>',lambda e:self.summary.configure(wraplength=max(420,e.width-24)))
        self.hint=ttk.Label(bottom,wraplength=610,justify='left')
        self.hint.pack(anchor='w',pady=4)
        ttk.Label(bottom,text='Gelb = Treffer. Türkis = ausgewählte Stelle.  '
                    'Pfeiltasten für Einzelbilder, K für Treffer, M für Markierung.',wraplength=610).pack(anchor='w')
        w.state('zoomed')
        w.geometry(f"{min(1000,w.winfo_screenwidth()-60)}x{min(970,w.winfo_screenheight()-80)}")
        w.minsize(690,630)
        w.bind('<Left>',lambda e:self.step(-1))
        w.bind('<Right>',lambda e:self.step(1))
        w.bind('<s>',lambda e:self.switch())
        w.bind('<k>',lambda e:self.next_hit())
        w.bind('<m>',lambda e:self.toggle_marks())
        w.bind('<Escape>',lambda e:w.destroy())
        w.bind('<Destroy>',self.cleanup)
        self.load()

    def adjust(self):
        if self.adjust_job is not None:self.w.after_cancel(self.adjust_job)
        def redraw():
            self.adjust_job=None
            if self.rows:self.show(self.current)
        self.adjust_job=self.w.after(25,redraw)

    def set_levels(self,*values):
        for v,x in zip(self.controls,values):v.set(x)

    def samples(self,q):
        return self.motion[q['id']]['actual' if self.only.get() else 'smooth']

    def cleanup(self,event):
        if event.widget==self.w:
            if self.adjust_job is not None:self.w.after_cancel(self.adjust_job)
            if self.job is not None:self.w.after_cancel(self.job)
            self.rows=[]

    def toggle_marks(self):
        self.mark.set(not self.mark.get())
        self.paint()

    def scale(self):
        self.lo,self.hi,self.begin,self.end=self.data['focus'] if self.focused else (100,3448,0,len(self.rows))
        self.detail.configure(text='Ganze Nacht' if self.focused else 'Spur vergrößern',state='normal' if self.data['pts'] else 'disabled')
        axis=self.axis
        axis.delete('all')
        ticks=range(self.lo,self.hi+1,100) if self.focused else (100,1000,2000,3000,3448)
        for v in ticks:
            axis.create_text((v-self.lo)*576/(self.hi-self.lo),10,text=str(v)+(' px' if v==self.hi else ''),fill='white',anchor='w' if v==self.lo else 'e' if v==self.hi else 'center')

    def export_features(self):
        from tkinter import filedialog
        import shutil
        name=filedialog.asksaveasfilename(parent=self.w,initialfile='Strukturen.csv',defaultextension='.csv')
        if name:shutil.copyfile(self.folder/'Strukturen.csv',name)
    def visible_tracks(self):
        return [q for q in self.active if self.pick.get() in ('Alle',q['id'])]
    def describe_feature(self):
        f=self.catalog[self.night.get()]
        items=self.visible_tracks()
        msg=f"{len(items)} Spuren · K± = Knickrichtung, V = Aufhellung. Phase {f['alpha']}°. OMNI bei der Erde {f['wind']:.0f} km/s."
        if len(items)==1:
            q=items[0]
            msg+=f" Bilder {q['pts'][0][0]}–{q['pts'][-1][1]} · {q['v']} ± {q['err']} km/s projiziert, bei radialer Bewegung {q['rad']} km/s."
        self.summary.config(text=msg+' Suchkandidaten, keine bestätigten Gasgeschwindigkeiten.')
    def goto_feature(self):
        self.pause()
        self.focused=False
        self.scale()
        self.target=None
        self.drawshape.set(True)
        self.describe_feature()
        items=self.visible_tracks()
        self.lens.set(len(items)==1)
        self.show(items[0]['pts'][0][0]-1 if len(items)==1 else self.current)

    def bend(self):
        self.night.set('18')
        self.lens.set(True)
        self.clean.set(True)
        self.mark.set(False)
        self.drawshape.set(True)
        self.load(55)

    def focus_track(self):
        self.pause()
        self.focused=not self.focused
        self.lens.set(self.focused)
        self.scale()
        self.target=None
        self.show(self.data['pts'][0][0] if self.focused else self.current)

    def switch(self):
        self.clean.set(not self.clean.get())
        self.change()

    def change(self):
        self.load(self.current,True)

    def locate(self,e):
        if not self.rows:return
        self.pause()
        self.target=(self.lo-100+(self.hi-self.lo)*min(1,max(0,e.x/576)))/3348
        self.show(min(self.end-1,max(self.begin,self.begin+int(e.y*(self.end-self.begin)/144))))

    def load(self,index=0,keep=False):
        if not keep:self.target=None;self.focused=False
        self.pause()
        self.hits=[]
        self.rows=[]
        if self.night.get()=='18':self.summary.configure(text='Türkis · Knick in Bildern 56–100, rund 54–55 km/s. Rosa · unsichere Aufhellung in Bildern 46–100. Marken aus fünf Bildern, im Original zum Vergleich eingeblendet. Gelbe Alttreffer sind unbestätigt.')
        self.play.configure(state='disabled')
        self.canvas.delete('all')
        self.hint.config(text='Lade Einzelbilder …')
        self.w.update_idletasks()
        try:
            tag=self.night.get()
            key='clear' if self.clean.get() else 'swan'
            self.chart=tk.PhotoImage(master=self.w,file=str(self.folder/f'plot-{key}{tag}.png'))
            self.rows=json.loads((self.folder/f'{key}{tag}.json').read_bytes())['frames']
            self.surface=None
            self.active=self.catalog[tag]['tracks']
            self.pick.configure(values=['Alle']+[q['id'] for q in self.active])
            if not keep:self.pick.current(0)
            self.data=self.meta[tag]
            if self.data['pts']:self.detail_img=tk.PhotoImage(master=self.w,file=str(self.folder/f'detail-{key}{tag}.png'))
            self.scale()
            self.summary.config(text=self.data['description'] if self.clean.get() else
                'Original mit Sternen. Gelbe Ringe zeigen einzelne Treffer der alten Testgeraden. Für die neu vermessenen Maxima „Sterne reduzieren“ einschalten (S).')
        except (OSError,ValueError,KeyError) as err:
            self.hint.config(text='Bildserie nicht verfügbar.')
            messagebox.showerror('Comet Tail',str(err),parent=self.w)
            return
        if self.night.get()=='18':self.summary.configure(text='Türkis · Knick in Bildern 56–100, rund 54–55 km/s. Rosa · unsichere Aufhellung in Bildern 46–100. Marken aus fünf Bildern, im Original zum Vergleich eingeblendet. Gelbe Alttreffer sind unbestätigt.')
        self.describe_feature()
        self.play.configure(state="normal")
        self.hits=[i for i,row in enumerate(self.rows) if row[1] is not None]
        self.seek.configure(to=len(self.rows))
        self.jump.configure(state='normal' if self.hits else 'disabled')
        self.show(index)

    def scrub(self):
        if self.rows and not self.busy:self.show(self.seek.get()-1)

    def paint(self):
        if not self.rows or not hasattr(self,'photo'):return
        c=self.canvas
        c.delete('all')
        w,h=c.winfo_width(),c.winfo_height()
        img=self.photo
        left=top=0
        z=1
        if self.lens.get():
            z=4
            items=self.visible_tracks()
            if len(items)==1:
                pts=items[0]['pts']
                mx,my=[sum(p[j] for p in pts)/len(pts)*size for j,size in [(2,960),(3,img.height())]]
            elif self.night.get()=='18':mx,my=270,326
            else:
                q=self.target if self.target is not None else (.04 if self.night.get()=='21' else .45)
                a,b=self.data['axis']
                mx,my=[(v+q*(u-v))*d for v,u,d in zip(a,b,(img.width(),img.height()))]
            left=max(0,min(img.width()-240,int(mx)-120))
            top=max(0,min(img.height()-118,int(my)-59))
            img=tk.PhotoImage(master=self.w,width=960,height=472)
            img.tk.call(str(img),'copy',str(self.photo),'-from',left,top,left+240,top+118,'-zoom',4,4)
        if w>10 and h>10:
            import math
            factor=max(math.ceil(img.width()/w),math.ceil(img.height()/h))
            # Keep both ends of all markers in the canvas throughout a sequence.
            if self.drawshape.get():
                for feature in self.visible_tracks():
                    gap=self.widths[feature['id']]*1.3*z
                    for _,_,cx,cy,_ in self.motion[feature['id']]['smooth']:
                        center=(cy*self.photo.height()-top)*z
                        if 0<=center<=img.height():
                            need=abs(center-img.height()/2)+gap
                            factor=max(factor,math.ceil(need/max(1,h/2-42)))
            if factor>1:img=img.subsample(factor)
        self.display=img
        x,y=(w-img.width())//2,(h-img.height())//2
        c.create_image(x,y,anchor='nw',image=img)
        def coord(px,py):return x+(px-left)*z*img.width()/960,y+(py-top)*z*img.height()/(472 if z==4 else self.photo.height())
        if self.drawshape.get():
            for q in self.visible_tracks():
                color='#ffadce' if 'V' in q['id'] else '#68ffef' if '+' in q['id'] else '#ffc37d'
                for start,last,cx,cy,dist in self.samples(q):
                    if start<=self.current+1<=last:
                        xx,yy=coord(cx*960,cy*self.photo.height())
                        gap=max(16,self.widths[q['id']]*1.3*z*img.width()/960)
                        if x<=xx<=x+img.width() and y<=yy<=y+img.height():
                            for side in (-1,1):
                                c.create_line(xx,yy+side*gap,xx,yy+side*(gap+12),fill=color,width=2)
                            c.create_text(xx,max(13,yy-gap-14),text=q['id'] if self.only.get() else '≈'+q['id'],anchor='s',fill=color)
        pos=self.rows[self.current][1]
        plot=self.plot
        plot.delete('all')
        plot.create_image(0,0,anchor='nw',image=self.detail_img if self.focused else self.chart)
        n=self.end-self.begin
        if self.drawshape.get():
            for q in self.visible_tracks():
                color='#ffadce' if 'V' in q['id'] else '#68ffef' if '+' in q['id'] else '#ffc37d'
                for start,last,cx,cy,dist in self.samples(q):
                    xx=(dist-self.lo)*576/(self.hi-self.lo)
                    yy=((start+last-1)/2-self.begin)*144/n
                    plot.create_oval(xx-2,yy-2,xx+2,yy+2,fill=color,outline='#142637')
        row=(self.current-self.begin+.5)*144/n
        plot.create_line(0,row,576,row,fill='#50fbe7',dash=(4,3))
        if self.mark.get():
            for j in self.hits:
                xx=(self.rows[j][1][2]-self.lo)*576/(self.hi-self.lo)
                yy=(j-self.begin+.5)*144/n
                plot.create_oval(xx-3,yy-3,xx+3,yy+3,fill='#ffd65b',outline='#112233')
        if self.target is not None:
            xx=(100+3348*self.target-self.lo)*576/(self.hi-self.lo)
            plot.create_line(xx,0,xx,144,fill='#50fbe7')
            a,b=self.data['axis']
            px,py=[o+size*(v+(u-v)*self.target) for o,size,v,u in zip((x,y),(img.width(),img.height()),a,b)]
            if z==4:px,py=coord((px-x)*960/img.width(),(py-y)*self.photo.height()/img.height())
            c.create_line(px-9,py,px+9,py,fill='#50fbe7',width=2)
            c.create_line(px,py-9,px,py+9,fill='#50fbe7',width=2)
        if self.mark.get() and pos:
            px,py=coord(pos[0]*960,pos[1]*self.photo.height())
            for color,stroke in [('#081e38',4),('#ffd65b',2)]:
                c.create_oval(px-12,py-12,px+12,py+12,outline=color,width=stroke,tags='candidate')

    def show(self,i):
        if not self.rows:return
        if self.focused and self.busy and i>=self.end:i=self.begin
        self.current=i%len(self.rows)
        if self.focused and not self.begin<=self.current<self.end:
            self.focused=False
            self.scale()
        utc,mark,blob=self.rows[self.current]
        contrast,gamma,light=[v.get() for v in self.controls]
        if self.flat.get() or (contrast,gamma,light)!=(100,100,0):
            import base64,io,numpy as np
            from PIL import Image
            a=np.asarray(Image.open(io.BytesIO(base64.b64decode(blob))),dtype='f')
            h,w=a.shape
            if self.surface is None:
                A,B,C,D,E=self.sky[('clear' if self.clean.get() else 'swan')+self.night.get()]
                y,x=np.ogrid[:h,:w]
                x=x/w-.5;y=y/h-.5
                self.surface=np.clip(A*x+B*y+C*x*x+D*y*y+E*x*y,-60,60).astype('f')
            level=np.arange(256,dtype='f')
            lut=np.uint8(.5+255*np.clip(((level-55)*(contrast/100)+55+light)/255,0,1)**(100/max(1,gamma)))
            pixels=lut[np.clip(a-self.surface+.5,0,255).astype('uint8') if self.flat.get() else a.astype('uint8')]
            self.photo=tk.PhotoImage(master=self.w,data=f'P5\n{w} {h}\n255\n'.encode()+pixels.tobytes(),format='ppm')
        else:self.photo=tk.PhotoImage(master=self.w,data=blob,format='png')
        self.seek.set(self.current+1)
        self.counter.config(text=f"Bild {self.current+1}/{len(self.rows)}   {utc[8:10]}.09. {utc[11:]} UTC")
        label=(f'Kandidat bei {mark[2]} Pixeln Kernabstand' if mark else 'Kein Treffer im aktuellen Bild')
        extra=f'  ·  Fadenkreuz bei {round(100+3348*self.target)} px' if self.target is not None else ''
        self.hint.config(text=('Nur Einzelmessungen' if self.only.get() else '≈ geglätteter Verlauf')+' · '+label+extra)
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
        if not self.busy:return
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


