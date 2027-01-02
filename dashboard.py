from pathlib import Path
import tkinter as tk
from tkinter import ttk,messagebox,filedialog
import os,json,io,base64,time,threading,queue,tempfile,webbrowser
from PIL import Image,ImageTk
import numpy as np
from comparison_ui import fmt,headers
from astrometry import solver,prepare,preview,image_class
BG='#0b131e'
PANEL='#142334'
FG='#e2edf8'
COLORS=['#52ebdc','#ffbf69','#82baff','#fa90c8','#aadd76','#e2a1ff','#fc8977','#a1edff','#e0e572','#9ca1ff','#ff94ac','#a0e3c2','#f1be94','#c6dcff','#faebff']

from series_ui import SeriesUI

from point_editor import PointEditor
from film_editor import FilmEditor
from acceleration import assess,summary
from viewer import Viewer
class Desk(SeriesUI,PointEditor,FilmEditor,Viewer):
    def __init__(self,root,base,tools,lab,examples,fields):
        self.root=root
        self.base=base
        self.folder=base/'examples'
        self.tools=tools
        self.lab=lab
        self.fields=fields
        self.job=None
        self.big=None
        self.custom=False
        self.importing=False
        self.cancel=threading.Event()
        self.closing=False
        root.protocol('WM_DELETE_WINDOW',self.close)
        self.temp=tempfile.TemporaryDirectory(prefix='CometTail-')
        self.loaded=[]
        self.palette=COLORS
        self.parameters={}
        self.result=None
        self.data=self.json('comparison')
        self.meta=self.json('frames')
        self.motion=self.json('motion')
        self.widths=self.json('widths')
        self.sky=self.json('sky')
        self.wind=self.json('features')
        self.shell=tk.Frame(root,bg=BG)
        self.shell.pack(fill='both',expand=True)
        self.top=tk.Frame(self.shell,bg=PANEL)
        self.top.pack(fill='x')
        self.label(self.top,'  SWAN · Beispiele  ',bold=True).pack(side='left')
        self.tabs={}
        for tag in self.data:self.tabs[tag]=self.button(self.top,tag+'.09.',lambda t=tag:self.night(t))
        self.own=self.button(self.top,'Eigene Bilder',self.imported)
        self.own.config(state='disabled')
        self.button(self.top,'＋ FITS / JPG laden',self.open)
        self.button(self.top,'Zeit­raffer',self.home)
        self.own_result=self.button(self.top,'Ergebnis',self.display_result)
        self.own_result.config(state='disabled')
        self.button(self.top,'FITS-Analyse',self.analyze)
        self.button(self.top,'Stopp',self.cancel.set)
        self.bar=tk.Frame(self.shell,bg=PANEL)
        self.bar.pack(fill='x')
        self.levels=[]
        for name,lo,hi,v in [('Kontrast',50,300,155),('Gamma',30,250,115),('Helligkeit',-80,80,0)]:
            self.label(self.bar,name).pack(side='left')
            s=tk.Scale(self.bar,from_=lo,to=hi,length=105,orient='horizontal',bg=PANEL,fg=FG,highlightthickness=0,troughcolor=BG)
            s.set(v);s.configure(command=lambda x:self.frame())
            s.pack(side='left');self.levels.append(s)
        self.button(self.bar,'Neutral',lambda:self.level(100,100,0))
        self.button(self.bar,'Schweif',lambda:self.level(155,115,0))
        self.clean=self.check(self.bar,'Sterne reduzieren',True,self.load)
        self.flat=self.check(self.bar,'Vignette',False,self.frame)
        self.mark=self.check(self.bar,'Marken',True,self.frame)
        self.only=self.check(self.bar,'Messpunkte betonen',False,self.frame)
        self.status=self.label(self.shell,'')
        self.status.pack(side='bottom',fill='x')
        self.grid=tk.Frame(self.shell,bg=BG)
        self.grid.pack(fill='both',expand=True)
        self.panels=[]
        self.positions=[(0,0,2,2),(0,2,1,1),(1,2,1,1),(0,3,2,1),(2,0,1,2),(2,2,1,2)]
        self.names=['Zeitraffer','Gesamtbild','Originalausschnitt','Auswertung','Weg und Zeit','Strukturspuren · km/s']
        self.bars=[]
        for i,name in enumerate(self.names):
            p=tk.Frame(self.grid,bg=PANEL)
            self.panels.append(p)
            h=tk.Frame(p,bg=PANEL);h.pack(fill='x');self.bars.append(h)
            self.label(h,name,bold=True).pack(side='left',padx=6)
            tk.Button(h,text='⛶',command=lambda j=i:self.full(j),fg=FG,bg=PANEL,bd=0).pack(side='right')
        self.arrange()
        self.film,self.field,self.crop=[self.canvas(p) for p in self.panels[:3]]
        self.field.bind('<Configure>',lambda e:self.still())
        self.crop.bind('<Configure>',lambda e:self.still())
        self.film.bind('<Configure>',lambda e:self.frame())
        self.film.bind('<Motion>',self.coords)
        self.info=tk.Text(self.panels[3],bg=PANEL,fg=FG,wrap='word',bd=0,width=1,height=1,padx=10,pady=8,font=('Segoe UI',11))
        self.info.pack(fill='both',expand=True)
        self.graph=self.canvas(self.panels[4])
        self.graph.bind('<Configure>',lambda e:self.plot())
        self.tablebar=self.bars[5]
        self.button(self.tablebar,'Alle',self.all)
        self.button(self.tablebar,'Einzel',self.single)
        self.button(self.tablebar,'CSV',self.export)
        self.tree=ttk.Treeview(self.panels[5],show='headings',selectmode='extended',height=1)
        for orientation in ('vertical','horizontal'):
            vert=orientation=='vertical'
            scroll=ttk.Scrollbar(self.panels[5],orient=orientation,command=self.tree.yview if vert else self.tree.xview)
            scroll.pack(side='right' if vert else 'bottom',fill='y' if vert else 'x')
            self.tree.configure(**{('yscrollcommand' if vert else 'xscrollcommand'):scroll.set})
        self.tree.pack(fill='both',expand=True)
        self.tree.bind('<<TreeviewSelect>>',self.selection)
        control=tk.Frame(self.panels[0],bg=PANEL);control.pack(fill='x',side='bottom')
        self.play=self.button(control,'▶',self.toggle)
        self.button(control,'‹',lambda:self.step(-1))
        self.button(control,'›',lambda:self.step(1))
        self.fps=ttk.Combobox(control,values=(1,2,3,5,10,15),width=3,state='readonly')
        self.fps.set(3);self.fps.pack(side='left')
        self.label(control,'B/s').pack(side='left')
        self.zoom=self.check(control,'4×',False,self.frame)
        self.seek=tk.Scale(control,from_=1,to=2,orient='horizontal',showvalue=False,bg=PANEL,troughcolor=BG,highlightthickness=0,command=lambda x:self.frame())
        self.seek.pack(side='left',fill='x',expand=True)
        self.seek.bind('<ButtonPress-1>',lambda e:self.stop())
        self.counter=self.label(self.bars[0],'');self.counter.pack(side='left')
        for i,p in enumerate(self.panels):
            def bind(w,j=i):
                if not isinstance(w,(tk.Button,tk.Checkbutton,tk.Scale,ttk.Combobox,ttk.Scrollbar)):
                    w.bind('<Double-Button-1>',lambda e:self.full(j))
                for child in w.winfo_children():bind(child,j)
            bind(p)
        root.bind('<Escape>',lambda e:self.back())
        root.bind('<Control-o>',lambda e:self.open())
        root.bind('<F1>',lambda e:self.help())
        menu=tk.Menu(root);root.config(menu=menu)
        for title,items in [('Datei',[('Projekt öffnen …   Strg+L',self.open_project),('Projekt speichern …   Strg+S',self.save_project),('FITS / JPG laden …   Strg+O',self.open),('Gelöste FITS-Kopie speichern',self.save),('Messwerte exportieren',self.export),('Import abbrechen',self.cancel.set),('Beenden',self.close)]),
                            ('Bearbeiten',[('Film · Ziehen, Umschalt+Klick, Rechtsklick',self.help),('Messpunkt zurücksetzen   Strg+Z',self.undo_move),('Messpunkte verschieben …',self.help)]),
                            ('Ansicht',[('Übersicht',self.home),('Alle Strukturen',self.all),('Eine Struktur',self.single)]+[(s,lambda j=i:self.full(j)) for i,s in enumerate(self.names)]),
                            ('Analyse',[('Knicke und Verdichtungen suchen',self.settings),('Ergebnis der eigenen Serie',self.display_result),('Geladene FITS-Serie auswerten',self.analyze),('Messreihen und Modelle',self.toggle_tools),('SWAN-Beispiele',lambda:self.night('18'))]),
                            ('Hilfe',[('Bedienung   F1',self.help),('Methodik',lambda:os.startfile(base/'index.html')),('ASTAP prüfen',self.check_astap),('Info',lambda:messagebox.showinfo('Comet Tail','Comet Tail 0.12.0 · Jost Jahn\nAmrum Software ist eine Projekt- und Sammelbezeichnung der Softwareangebote von Jost Jahn.'))])]:
            sub=tk.Menu(menu,tearoff=0);menu.add_cascade(label=title,menu=sub)
            for s,fn in items:sub.add_command(label=s,command=fn)
        self.editor_init();self.film_init();self.controls17()
        self.night('18')

    def json(self,name):return json.loads((self.folder/(name+'.json')).read_bytes())
    def label(self,p,s,bold=False):return tk.Label(p,text=s,bg=PANEL,fg=FG,font=('Segoe UI',10,'bold' if bold else 'normal'),anchor='w')
    def button(self,p,s,fn):
        b=tk.Button(p,text=s,command=fn,bd=0,padx=7,pady=4,bg='#24394e',fg=FG,activebackground='#80e1d6')
        b.pack(side='left',padx=2,pady=3);return b
    def check(self,p,s,v,fn):
        var=tk.BooleanVar(value=v)
        tk.Checkbutton(p,text=s,variable=var,command=fn,bg=PANEL,fg=FG,selectcolor=BG).pack(side='left')
        return var
    def canvas(self,p):
        c=tk.Canvas(p,bg='#060c14',highlightthickness=0,width=1,height=1)
        c.pack(fill='both',expand=True);return c
    def arrange(self):
        # Keep the film at 52% width even when the table requests more space.
        for p,(x,y,w,h) in zip(self.panels,[(0,0,.52,.63),(.52,0,.25,.34),(.52,.34,.25,.29),(.77,0,.23,.63),(0,.63,.52,.37),(.52,.63,.48,.37)]):
            p.place(relx=x,rely=y,relwidth=w,relheight=h,x=3,y=3,width=-6,height=-6)
    def back(self):
        if self.big is None:return
        self.root.attributes('-fullscreen',False)
        self.big=None
        self.grid.pack_forget()
        for w in [self.top,self.bar,self.ribbon,self.status]:w.pack(fill='x',side='bottom' if w==self.status else 'top')
        self.grid.pack(fill='both',expand=True);self.arrange()
    def full(self,i):
        if self.big==i:self.back();return 'break'
        self.home();self.big=i
        for w in [self.top,self.bar,self.ribbon,self.status]:w.pack_forget()
        for p in self.panels:p.place_forget()
        self.panels[i].place(x=0,y=0,relwidth=1,relheight=1)
        self.root.attributes('-fullscreen',True);return 'break'
    def home(self):
        self.back();self.tools.pack_forget();self.shell.pack(fill='both',expand=True)
        if self.activepage:
            self.activepage.destroy();self.activepage=None
            self.bar.pack(fill='x');self.ribbon.pack(fill='x');self.grid.pack(fill='both',expand=True)
    def toggle_tools(self):self.show_tools()
    def help(self):
        messagebox.showinfo('Comet Tail · Hilfe','Pfeile links und rechts wechseln die Aufnahme. Durchgezogene Marken sind Messungen, gestrichelte sind interpoliert oder extrapoliert. Neu messen prüft den Verlauf erneut, auch jenseits der bisherigen Messungen. Bilder bestimmt Gruppengröße, Bestätigungszahl und Stacklänge.\n\nIm Film tatsächliche Marken ziehen, mit Umschalt+Klick setzen und mit Rechtsklick entfernen. Für neue Punkte eine Spur auswählen. Strg+S speichert die aktive Nacht, Strg+L lädt sie.\n\nBei einer ausgewählten Spur zeigt die helle Kurve die Parabel und Rosa den Abschnittsfit. Positive Beschleunigung bedeutet zunehmende Geschwindigkeit nach außen. ΔBIC über 6 spricht für das jeweilige Modell gegenüber einer Geraden. Unsicherheit aus Blockauslassungen.\n\nRunde Punkte im Weg-Zeit-Diagramm senkrecht ziehen. Die Zeit und die quadratischen Gruppenpunkte bleiben fest. Strg+Z nimmt die letzte Korrektur der Nacht zurück. Änderungen gelten bis zum Schließen oder zur Neuanalyse. Als CSV sichern.\n\nDoppelklick vergrößert ein Teilfenster. Esc stellt die Übersicht wieder her.\n\nStrg oder Umschalt wählt mehrere Tabellenzeilen. Alle zeigt die gesamte Nacht. Glatte Marken (≈) sind Schätzungen. Nur Messungen lässt Lücken frei.\n\nDatei → FITS / JPG laden prüft das WCS. ASTAP löst fehlende Koordinaten auf einer Kopie. Ohne gültige Lösung bleiben die astrometrischen Berechnungen gesperrt. Ab vier gelösten Bildern startet die Struktursuche automatisch. Struktursuche öffnet die Parameter für Bildzeiten, Projektion und Wind. Ergebnis holt die letzte Auswertung zurück. Für eine Serienanalyse sind FITS mit Aufnahmezeiten und Startzentrum nötig.')
    def level(self,*args):
        for s,v in zip(self.levels,args):s.set(v)
        self.frame()
    def columns(self,names,rows):
        self.tree.delete(*self.tree.get_children())
        self.values=rows
        self.tree.configure(columns=list(range(len(names))))
        self.bars[5].winfo_children()[0].config(text='Dateien · WCS' if self.custom else 'Strukturspuren · km/s')
        self.tablebar.winfo_children()[-1].config(text='FITS' if self.custom else 'CSV')
        for i,name in enumerate(names):
            self.tree.column(i,width=80 if not self.custom else 145,minwidth=56,anchor='w' if not i else 'e')
            self.sort(i,False,name,False)
        for j,(k,r) in enumerate(rows.items()):
            self.tree.insert('','end',iid=k,values=[fmt(x) for x in r],tags=(k,))
            self.tree.tag_configure(k,foreground=COLORS[j%len(COLORS)])
    def sort(self,i,rev,name,move=True):
        if move:
            val=lambda k:self.values[k][i]
            keys=[k for k in self.values if val(k)!=None]
            for j,k in enumerate(sorted(keys,key=val,reverse=rev)+[k for k in self.values if val(k)==None]):self.tree.move(k,'',j)
        self.tree.heading(i,text=name,command=lambda:self.sort(i,not rev,name))
    def night(self,t):
        self.home();self.stop();self.custom=False;self.tag=t
        for k,b in self.tabs.items():b.configure(bg='#236385' if k==t else '#24394e')
        self.tracks={q['row'][0]:q for q in self.data[t]['tracks']}
        self.reset_film()
        self.colors={k:COLORS[i%len(COLORS)] for i,k in enumerate(self.tracks)}
        self.columns(headers,{k:q['row'] for k,q in self.tracks.items()})
        self.images=[Image.open(self.folder/(s+t+'.png')).copy() for s in ('field','crop')]
        self.still();self.zoom.set(False)
        if self.tracks:self.tree.selection_set(next(iter(self.tracks)))
        self.load(self.meta[t]['n'])
        self.selection()
        self.status.config(text='  SWAN · X09 · '+self.meta[t]['utc']+'   |   Film · ziehen, Umschalt+Klick setzen, Rechtsklick löschen · Strg+Z zurück · Strg+S sichern · Doppelklick für Vollbild · Esc zurück')
    def load(self,n=None):
        self.stop()
        if self.custom:return
        if self.tag=='Eigene':return self.own_rows(n)
        self.variant=('wcs' if self.wcs.get() else 'clear' if self.clean.get() else 'swan')+self.tag
        self.rows=self.json(self.variant)['frames']
        self.seek.config(to=len(self.rows));self.seek.set(n or self.seek.get());self.frame()
    def draw(self,c,img):
        w,h=c.winfo_width(),c.winfo_height()
        scale=min(w/img.width,h/img.height)
        im=img.resize((max(1,int(img.width*scale)),max(1,int(img.height*scale))),Image.Resampling.BILINEAR)
        c.photo=ImageTk.PhotoImage(im);c.delete('all')
        x,y=(w-im.width)/2,(h-im.height)/2
        c.create_image(x,y,image=c.photo,anchor='nw')
        return x,y,im.width,im.height
    def still(self):
        if not hasattr(self,'images'):return
        x,y,w,h=self.draw(self.field,self.images[0]);self.draw(self.crop,self.images[1])
        if not self.custom:
            if self.tag=='Eigene':
                pts=self.result['info']['box']
                sw,sh=self.images[0].size
                self.field.create_line(*[z for u,v in pts+pts[:1] for z in (x+w*u/sw,y+h*v/sh)],fill=COLORS[0],width=2)
                return
            meta=self.meta[self.tag];a,b,c,d=meta['box']
            self.field.create_rectangle(x+w*a/meta['width'],y+h*b/meta['height'],x+w*c/meta['width'],y+h*d/meta['height'],outline=COLORS[0],width=2)
    def frame(self):
        if not hasattr(self,'rows') or not self.rows:return
        n=min(len(self.rows),max(1,self.seek.get()))
        marks=[]
        if self.custom:
            if self.current!=n:
                self.current=n
                try:im=preview(self.loaded[n-1][0])
                except Exception as e:
                    self.film.delete('all');self.film.create_text(15,30,text=str(e),anchor='w',fill=FG);self.field.delete('all');self.crop.delete('all');self.images=[Image.new('L',(2,2))]*2;self.current=None;return
                w,h=im.size
                self.images=[im,im.crop((w//4,h//4,3*w//4,3*h//4))];self.still()
                if self.tree.selection()!=(str(n),):self.tree.selection_set(str(n))
                self.tree.see(str(n))
            im=self.images[0];stamp=self.loaded[n-1][0].name[:35]
        else:
            stamp=self.rows[n-1][0][11:19]+' UTC'
            im=self.movie(n)
            marks=self.marks
        self.counter.config(text=f'{stamp}   ·   {n}/{len(self.rows)}')
        a=np.asarray(im,dtype='f')
        if self.flat.get() and not self.custom and self.tag=='Eigene':a=self.own_sky(a)
        elif self.flat.get() and not self.custom and self.variant in self.sky and not (self.horizontal.get() or self.isolate.get() or self.stack.get()!='Aus'):
            A,B,C,D,E=self.sky[self.variant];y,x=np.ogrid[:im.height,:im.width];x=x/im.width-.5;y=y/im.height-.5
            a=a-np.clip(A*x+B*y+C*x*x+D*y*y+E*x*y,-60,60)
        contrast,gamma,light=[s.get() for s in self.levels]
        lut=np.uint8(.5+255*np.clip(((np.arange(256)-55)*contrast/100+55+light)/255,0,1)**(100/max(1,gamma)))
        im=Image.fromarray(lut[np.uint8(np.clip(a,0,255))])
        z=4 if self.zoom.get() else 1
        left=top=0
        if z>1:
            _,u,v,_=next((m for m in marks if m[0]==self.currentkey()),('',.5,.5,False))
            left=max(0,min(.75,u-.125));top=max(0,min(.75,v-.125))
            im=im.crop((left*im.width,top*im.height,(left+.25)*im.width,(top+.25)*im.height))
        x,y,w,h=self.draw(self.film,im);self.rect=(x,y,w,h,z,left,top)
        if not self.mark.get():return
        for k,u,v,est in marks:
            sx=x+w*z*(u-left);sy=y+h*z*(v-top)
            if not (x<=sx<=x+w and y<=sy<=y+h):continue
            nx,ny=self.normal
            gap=max(9,self.widths[k]*w*z/(960 if not self.horizontal.get() else 1070))
            color=self.colors[k]
            for sign in (-1,1):
                self.film.create_line(sx+nx*sign*gap,sy+ny*sign*gap,sx+nx*sign*(gap+32),sy+ny*sign*(gap+32),fill=color,width=3 if not est and self.only.get() else 2,dash=(5,4) if est else ())
            self.film.create_text(sx-nx*(gap+41),sy-ny*(gap+41),text=('≈' if est else '')+k,fill=color)
    def stop(self):
        if self.job:self.root.after_cancel(self.job)
        self.job=None;self.play.config(text='▶')
    def toggle(self):
        if self.job:return self.stop()
        self.play.config(text='Ⅱ')
        def tick():
            self.seek.set(self.seek.get()%len(self.rows)+1)
            self.job=self.root.after(round(1000/int(self.fps.get())),tick)
        tick()
    def step(self,d):
        self.stop();self.seek.set((self.seek.get()-1+d)%len(self.rows)+1)
    def all(self):
        if not self.custom:self.tree.selection_set(*self.tree.get_children());self.zoom.set(False)
    def single(self):
        if not self.custom and self.tree.selection():self.tree.selection_set(self.tree.selection()[0])
    def selection(self,*args):
        keys=self.tree.selection()
        if len(keys)==1:self.focusKey=keys[0]
        self.info.config(state='normal');self.info.delete('1.0','end')
        if self.custom:
            if not keys:return
            n=int(keys[0]);self.seek.set(n)
            p,sol,source,dest=self.loaded[n-1]
            self.info.insert('end',p.name+'\n\n'+source)
            if sol:
                _,scale,ra,dec=sol
                self.info.insert('end',f'\n\nBildmitte · WCS\nRA {ra:.6f}°\nDec {dec:+.6f}°\n{scale:.4f} ″/Pixel\n\nMaus über dem Bild für Koordinaten. Der Ausschnitt zeigt die Bildmitte.')
                self.fields[0].delete(0,'end');self.fields[0].insert(0,str(round(scale,6)))
            else:self.info.insert('end','\nKeine astrometrischen Berechnungen möglich.')
        else:
            unit=self.data[self.tag].get('units','km/s')
            if not self.tracks:self.info.insert('end','Keine ausreichend lange Spur.\n')
            for k in keys:
                if k not in self.tracks:continue
                _,n,v,se,g,sg,d,r,rg=self.tracks[k]['row']
                self.info.tag_configure(k,foreground=self.colors[k],font=('Segoe UI',12,'bold'))
                self.info.insert('end',k+(' · Knick' if 'K' in k else ' · Verdichtung')+'\n',k)
                self.info.insert('end',f'{n} Einzelbilder\n{fmt(v)} ± {fmt(se)} {unit}\nGruppe {fmt(g)} ± {fmt(sg)}\nΔ {fmt(d)} · Axial {fmt(r)} {unit}\n\n')
                self.info.insert('end',summary(self.tracks[k],unit=='″/min')+'\n')
            if self.tag=='Eigene':self.describe_result()
            else:self.info.insert('end',self.data[self.tag].get('note','')+'\nAxial setzt radiale Bewegung voraus. Sonnenwind bei der Erde '+str(self.wind[self.tag]['wind'])+' km/s. Helle gestrichelte Kurve · Parabel. Rosa · zwei Abschnitte.')
        self.info.config(state='disabled');self.plot()
    def plot(self):
        self.targets=[]
        c=self.graph;c.delete('all')
        qs=[] if self.custom else [self.tracks[k] for k in self.tree.selection() if k in self.tracks]
        if not qs:
            c.create_text(12,25,text='Keine Formmessungen für diese Auswahl.',fill=FG,anchor='w');return
        w,h=c.winfo_width()-100,c.winfo_height()-76
        if min(w,h)<10:return
        X,Y=zip(*(p for q in qs for a in ('a','b','la','lb') for p in q[a]))
        x0,x1,y0,y1=min(X),max(X),min(Y),max(Y)
        def xy(p):return 68+w*(p[0]-x0)/(x1-x0),30+h*(y1-p[1])/(y1-y0)
        def label(x,y,t):c.create_text(x,y,text=t,fill=FG)
        angular=self.data[self.tag].get('units')=='″/min'
        label(104,12,'Kernabstand (″)' if angular else 'Kernabstand (1.000 km)')
        label(68+w/2,h+65,'Minuten ab '+self.data[self.tag]['start']+' UTC')
        label(w-36,12,'● ziehen   □ Gruppen')
        for j in range(6):
            f=j/5
            c.create_line(65,30+f*h,w+68,30+f*h,fill='#30485b')
            label(32,30+f*h,fmt((y1-(y1-y0)*f)/(1 if angular else 1000)))
            label(68+f*w,h+45,fmt((x0+(x1-x0)*f)/60))
        for q in qs:
            if len(qs)==1:
                model=assess(q,angular)
                for name,col in [('curve','#cbefff'),('broken','#ff92bb')]:
                    if name in model:c.create_line(*[v for p in model[name] for v in xy(p)],fill=col,width=2,dash=(3,3))
            for a in ['b','a']:
                color='#ffc266' if len(qs)==1 and a=='b' else self.colors[q['row'][0]]
                if q['l'+a]:c.create_line(*[v for p in q['l'+a] for v in xy(p)],fill=color,width=2,dash=(7,5) if a=='b' else ())
                for j,p in enumerate(q[a]):
                    u,v=xy(p)
                    if a=='a':
                        k=q['row'][0]
                        actual=self.motion[k]['actual']
                        if j<len(actual) and len(q[a])>=3:
                            self.targets.append((u,v,q,j,(y1-y0)/h))
                        edited=j<len(actual) and actual[j][0] in q.get('edited',[])
                        c.create_oval(u-4,v-4,u+4,v+4,fill=color,outline='white' if edited else BG,width=2 if edited else 1)
                    else:c.create_rectangle(u-4,v-4,u+4,v+4,outline=color)
    def export(self):
        if not self.custom and self.tag=='Eigene':return self.export_result()
        if not self.custom:return self.export_example()
        else:self.save()


    def check_astap(self):
        path=solver()
        if path:messagebox.showinfo('ASTAP',str(path)+'\nEin passender Sternkatalog wird benötigt.')
        elif messagebox.askyesno('ASTAP installieren?', 'Ohne ASTAP sind bei fehlender WCS-Lösung keine astrometrischen Berechnungen möglich. Offizielle Installationsseite für ASTAP und Sternkatalog öffnen? Danach die Bilder erneut laden.'):
            webbrowser.open('https://www.hnsky.org/astap.htm')
    def coords(self,e):
        if not self.custom or not self.current or not hasattr(self,'rect'):return
        path,sol,*_=self.loaded[self.current-1]
        if sol is None:return
        x,y,w,h,z,l,t=self.rect
        if not x<=e.x<x+w or not y<=e.y<y+h:return
        a,b=self.images[0].size
        u,v=((e.x-x)/w/z+l)*a-.5,(1-(e.y-y)/h/z-t)*b-.5
        ra,dec=sol[0].all_pix2world([[u,v]],0)[0]
        self.status.config(text=f'{path.name}    x {u:.1f}    y {v:.1f}  ·  RA {ra:.6f}°    Dec {dec:+.6f}°')
    def open(self):
        if self.importing:return
        paths=filedialog.askopenfilenames(filetypes=[('FITS und JPG','*.fit *.fits *.fts *.jpg *.jpeg')])
        if not paths:return
        self.import_files(paths)
    def close(self):
        if self.importing:
            self.closing=True
            self.cancel.set()
            self.status.config(text='Beende eigene Arbeiten …')
            self.root.after(200,self.close)
        else:self.root.destroy()
    def import_files(self,paths):
        self.home();self.stop();self.importing=True;self.cancel.clear()
        events=queue.Queue();exe=solver()
        dest=Path(tempfile.mkdtemp(dir=self.temp.name));start=time.monotonic()
        answer=queue.Queue()
        def work():
            out=[];types=[];fail=[];skipped=0
            for j,path in enumerate(map(Path,paths)):
                if self.cancel.is_set():break
                events.put(('status',f'Bildtyp · {j+1}/{len(paths)} · {path.name}'))
                try:kind=image_class(path)
                except Exception as e:
                    fail.append(path.name+' · '+str(e))
                    continue
                types.append((path,kind))
            count=sum(k is None for p,k in types)
            yes=False
            if count and not self.cancel.is_set():
                events.put(('ask',count))
                while not self.cancel.is_set():
                    try:yes=answer.get(timeout=.25);break
                    except queue.Empty:pass
            for j,(path,kind) in enumerate(types):
                if self.cancel.is_set():break
                if kind is False or (kind is None and not yes):
                    skipped+=1;continue
                def notify(s):
                    eta=f' · ca. {(time.monotonic()-start)*(len(types)-j)/j:.0f} s verbleibend' if j else ''
                    events.put(('status',f'{j+1}/{len(types)} · {path.name} · {s}'+eta))
                notify('WCS')
                try:
                    sol,source,copy=prepare(path,exe,dest/f'{j:05}.fits',True,self.cancel,notify)
                    out.append((path,sol,source,copy))
                except InterruptedError:break
                except Exception as e:out.append((path,None,str(e),None))
            events.put(('done',(out,skipped,fail)))
        def poll():
            while not events.empty():
                kind,v=events.get()
                if kind=='status':self.status.config(text=v)
                if kind=='ask':
                    answer.put(not self.cancel.is_set() and messagebox.askyesno('Comet Tail · LIGHT bestätigen',
                        f'{v} Dateien ohne Bildtyp. Sind alle diese Bilder LIGHT-Aufnahmen? Bei Nein werden sie übersprungen. Darks, Flats und Bias werden nicht gelöst.'))
                if kind=='done':
                    self.importing=False
                    if self.closing:return
                    if self.cancel.is_set():
                        self.status.config(text='Import abgebrochen. Gespeicherte WCS-Lösungen bleiben erhalten.');return
                    out,skipped,fail=v
                    if skipped or fail:
                        messagebox.showinfo('Comet Tail · Import',f'{skipped} Bilder ohne LIGHT-Freigabe ausgelassen. {len(fail)} Lesefehler.'+'\n'+'\n'.join(fail[:5]))
                    if not out:
                        self.status.config(text='Keine passenden LIGHT-Aufnahmen.');return
                    self.loaded=out;self.own.config(state='normal',text=f'Eigene · {len(out)} Bilder')
                    self.result=None;self.parameters={};self.own_result.config(state='disabled')
                    self.imported()
                    if len(out)>=4 and all(r[1] for r in out):self.find({'count':self.number()})
                    if not exe and any('ASTAP fehlt' in r[2] for r in out):self.check_astap()
                    return
            self.root.after(120,poll)
        threading.Thread(target=work,daemon=True).start();poll()
    def imported(self):
        if not self.loaded:return
        self.home();self.stop();self.custom=True;self.current=None
        for b in self.tabs.values():b.config(bg='#24394e')
        self.rows=self.loaded
        self.zoom.set(False)
        rows={}
        for i,(p,sol,source,copy) in enumerate(self.loaded,1):
            rows[str(i)]=[p.name,source if sol else 'Ungelöst',*(list(map(float,sol[1:])) if sol else [None]*3)]
        self.columns(['Datei','Lösung','″/Pixel','RA °','Dec °'],rows)
        self.seek.config(to=len(self.rows));self.seek.set(1)
        self.tree.selection_set('1');self.frame();self.selection()
        self.status.config(text=f'{sum(bool(r[1]) for r in self.loaded)} von {len(self.loaded)} Bildern astrometriert · Originale unverändert · Sternfilter und Vignette nur im Archiv')
    def save(self):
        if not self.custom or not self.current:return messagebox.showinfo('Comet Tail','Zuerst ein gelöstes eigenes Bild wählen.')
        p,sol,source,path=self.loaded[self.current-1]
        if not sol:return messagebox.showwarning('Comet Tail','Keine gültige WCS-Lösung.')
        name=filedialog.asksaveasfilename(initialfile=p.stem+'-WCS.fits',defaultextension='.fits')
        if name:
            import shutil
            try:
                with path.open('rb') as src,open(name,'xb') as dst:shutil.copyfileobj(src,dst)
            except OSError as e:messagebox.showerror('Comet Tail',str(e))
    def analyze(self):
        if not self.custom and self.tag!='Eigene':return self.show_tools()
        if len(self.loaded)<2 or not all(r[1] for r in self.loaded):
            return messagebox.showwarning('Comet Tail','Mindestens zwei gelöste Aufnahmen mit DATE-OBS und EXPTIME laden.')
        self.lab([r[3] for r in self.loaded])
