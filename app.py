import tkinter as tk
from tkinter import ttk,filedialog,messagebox
from pathlib import Path
import sys,os,ctypes
from model import measure,readrows
if len(sys.argv)==5:
    Path(sys.argv[1]+'.result.txt').write_text(measure(readrows(Path(sys.argv[1]).read_text(encoding='utf-8-sig')),*map(float,sys.argv[2:])),encoding='utf8')
    sys.exit()
mutex=ctypes.windll.kernel32.CreateMutexW(None,False,'Local\CometTailGui')
if ctypes.windll.kernel32.GetLastError()==183: sys.exit()
root=tk.Tk()
root.title('Comet Tail 0.12.0 · Schweifanalyse')
base=Path(__file__).parent
root.iconbitmap(str(base/'comet.ico'))
root.geometry(f'{max(960,root.winfo_screenwidth()-60)}x{max(620,root.winfo_screenheight()-100)}')
root.state('zoomed')
tools=ttk.Frame(root)
style=ttk.Style(root)
style.theme_use('clam')
style.configure('.',background='#142334',foreground='#e2edf8',fieldbackground='#0b131e')
style.configure('TButton',background='#24394e')
style.map('TButton',background=[('active','#356381')])
style.map('TCombobox',fieldbackground=[('readonly','#24394e')],foreground=[('readonly','white')])
style.configure('Treeview',background='#111c29',fieldbackground='#111c29',foreground='white',rowheight=24)
style.configure('Treeview.Heading',background='#22394e',foreground='white')
style.map('Treeview',background=[('selected','#345578')])
p=ttk.Frame(tools,padding=18)
p.pack(fill='both',expand=True)
p.columnconfigure(1,weight=1)
p.rowconfigure(5,weight=1)
ttk.Label(p,text='Koma und Schweif',font=('Segoe UI',18,'bold')).grid(row=0,columnspan=3,sticky='w')
fields=[]
for i,label in enumerate(['Skala [″/Pixel]','Abstand Beobachter–Komet [AE]','Sonnenwind [km/s] · Szenario'],1):
    ttk.Label(p,text=label).grid(row=i,column=0,sticky='w')
    e=ttk.Entry(p)
    e.grid(row=i,column=1,sticky='ew')
    fields.append(e)
fields[-1].insert(0,'400')
ttk.Label(p,text='Sekunden ab Start  ;  Position entlang Achse [Pixel]  ;  fortlaufender Winkel [°]').grid(row=4,columnspan=3,pady=8)
data=tk.Text(p,width=65,height=10,bg='#0b131e',fg='white',insertbackground='white')
data.grid(row=5,columnspan=3,sticky='nsew')
result=tk.StringVar()
def run():
    try: result.set(measure(readrows(data.get('1.0','end')),*[float(e.get().replace(',','.')) for e in fields]))
    except Exception as ex: result.set('Eingaben prüfen · '+str(ex))
def load():
    f=filedialog.askopenfilename()
    if f:
        try: s=Path(f).read_text(encoding='utf-8-sig')
        except Exception as ex: return messagebox.showerror('Comet Tail',str(ex))
        data.delete('1.0','end')
        data.insert('1.0',s)
        result.set('')
for i,(title,fn) in enumerate([('Datei laden',load),('Berechnen',run),('Hilfe · F1',lambda:os.startfile(base/'index.html'))]):
    ttk.Button(p,text=title,command=fn).grid(row=6,column=i,pady=10)
root.bind('<F1>',lambda e:os.startfile(base/'index.html'))
ttk.Label(p,textvariable=result,justify='left',width=70).grid(row=7,columnspan=3,sticky='w')
root.minsize(630,550)
import threading,queue,time,csv
from science import analyze,model
def laboratory(loaded=None):
    if loaded is None and desk.loaded and all(r[1] for r in desk.loaded):
        loaded=[r[3] for r in desk.loaded]
    w=desk.page('FITS und Modelle')
    box=ttk.Frame(w,padding=14)
    box.pack(fill='both',expand=True)
    box.columnconfigure(0,weight=1)
    def label(s):
        ttk.Label(box,text=s,wraplength=650).grid(sticky='w',pady=4)
    def entry(s):
        e=ttk.Entry(box,width=75)
        e.insert(0,s)
        e.grid(sticky='ew')
        return e
    label('FITS-Serie · Startzentrum x y in Pixeln ab 0 · optional Prüfperiode in Stunden und Toleranz in Sekunden')
    center=entry('')
    if loaded:
        try:
            from astrometry import read_image
            from series import locate,stretch
            im=stretch(loaded[0])
            c=locate(im)[0];center.insert(0,f'{round(c[0])} {round(im.height-c[1])}')
            label(str(len(loaded))+' gelöste Aufnahmen · '+loaded[0].name)
        except Exception:pass
    label('Knotensuche optional · Bildwinkel in Grad, Endabstand in Pixeln, km/Pixel · z. B. 337.5 1800 353')
    knot=entry('')
    masters=['','']
    def choose(i):
        masters[i]=filedialog.askopenfilename(parent=w)
        buttons[i].configure(text=names[i]+' · '+(Path(masters[i]).name if masters[i] else 'ohne'))
    names=['Masterdark','Korrigiertes Masterflat']
    buttons=[]
    for i in range(2):
        buttons.append(ttk.Button(box,text=names[i]+' · ohne',command=lambda i=i:choose(i)))
        buttons[-1].grid(sticky='w')
    status=tk.StringVar()
    def start():
        try:
            track=tuple(map(float,knot.get().split()))
            if track and (len(track)!=3 or not 430<=track[1]<=30000 or track[2]<=0):
                raise ValueError('Winkel, Endabstand 430–30000 und km/Pixel prüfen')
            vals=center.get().split()
            x,y=map(int,vals[:2])
            if len(vals) not in [2,4] or min(x,y)<0:raise ValueError('x y oder x y Stunden Sekunden')
            trial=tuple(map(float,vals[2:]))
        except Exception as e:
            status.set(str(e));return
        if loaded is None:
            status.set('Zuerst über Datei → FITS / JPG laden und danach Analyse → Geladene FITS-Serie auswerten wählen.')
            return
        paths=loaded
        if len(paths)<2:return status.set('Mindestens zwei Dateien auswählen')
        cal=masters.copy()
        q=queue.Queue()
        starttime=time.monotonic()
        def work():
            try:q.put(('done',analyze(paths,(x,y),cal,trial,lambda i,n:q.put(('progress',(i,n))),track)))
            except Exception as e:q.put(('error',str(e)))
        def poll():
            while not q.empty():
                kind,val=q.get()
                if kind=='progress':
                    i,n=val
                    bar['value']=100*i/n
                    status.set(f'{i}/{n} · noch etwa {(time.monotonic()-starttime)*(n-i)/i:.0f} s')
                else:
                    go.configure(state='normal')
                    if kind=='error':status.set('Comet Tail · '+val);return
                    text,rows=val[:2]
                    if len(val)==3:
                        show_track(*val[2],text)
                    status.set(text)
                    f=filedialog.asksaveasfilename(parent=w,defaultextension='.csv')
                    if f:
                        try:
                            with open(f,'x',newline='',encoding='utf-8-sig') as stream:
                                writer=csv.writer(stream,delimiter=';')
                                writer.writerow(['mid','x','y','peak','inner_deg','outer_deg']+[f'{r}_{k*5}' for r in ['inner','outer'] for k in range(72)])
                                writer.writerows(rows)
                        except OSError as e:messagebox.showerror('Comet Tail',str(e),parent=w)
                    return
            w.after(150,poll)
        go.configure(state='disabled')
        status.set('Lese Aufnahmezeiten …')
        threading.Thread(target=work,daemon=True).start()
        poll()
    go=ttk.Button(box,text='FITS auswählen, auswerten und CSV speichern',command=start)
    go.grid(sticky='ew',pady=6)
    bar=ttk.Progressbar(box)
    bar.grid(sticky='ew')
    ttk.Label(box,textvariable=status,wraplength=640).grid(sticky='w')
    label('Modellszenario · Sekunden, Startgeschwindigkeit, Relaxationszeit [s], Windvektor und Kometenvektor [km/s], Messachse (Einheitsvektor), Periode [h], Expansion [km/s], Radius [km]. Dezimalpunkt verwenden.')
    line=entry('600 10 900 400 0 0 20 0 0 1 0 0 8 0.5 500')
    answer=tk.StringVar()
    def compute():
        try: answer.set(model(line.get()))
        except Exception:answer.set('Bitte 15 Zahlen, normierte Achse und positive Zeitkonstanten prüfen.')
    ttk.Button(box,text='Wind und Spiraljet berechnen',command=compute).grid(sticky='ew')
    ttk.Label(box,textvariable=answer).grid(sticky='w')
ttk.Button(p,text='FITS-Serie · Periodenprüfung · Wind und Spiraljet',command=laboratory).grid(row=8,columnspan=3,sticky='ew')
def view_report(title):
    from tkinter.scrolledtext import ScrolledText
    w=desk.page(title)
    text=ScrolledText(w,width=90,height=33,wrap='word',font=('Segoe UI',11),padx=16,pady=10)
    text.pack(fill='both',expand=True)
    text.tag_configure('head',font=('Segoe UI',15,'bold'),foreground='#12526b')
    text.photos=[]
    return text

def show_track(m,values,times,result):
    import numpy as np
    text=view_report('Knotenprüfung')
    text.insert('end','Wandert ein Knoten vom Kern weg?\n','head')
    text.insert('end',result+'\n\n')
    chart=tk.Canvas(text,width=660,height=300,bg='#081e38',highlightthickness=0)
    a=np.uint8(np.clip(105+26*values,0,255))
    raw=a[np.linspace(0,len(a)-1,230).astype(int)[:,None],np.linspace(0,a.shape[1]-1,570).astype(int)]
    photo=tk.PhotoImage(data=b'P6\n570 230\n255\n'+np.repeat(raw[:,:,None],3,axis=2).tobytes(),format='PPM')
    text.photos.append(photo)
    chart.create_image(70,25,anchor='nw',image=photo)
    chart.create_text(350,12,text='Abstand zum Kern in Pixeln →',fill='white')
    chart.create_text(33,130,text='Bildfolge ↓',fill='white')
    for xpos,val in [(70,100),(610,100+3*(a.shape[1]-1))]:
        chart.create_text(xpos,275,text=str(val),fill='white')
    chart.create_line(*[coord for j,t in enumerate(times) for coord in (70+569*((m['start']-100)+(m['end']-m['start'])*t/times[-1])/(3*(a.shape[1]-1)),25+229*j/(len(times)-1))],fill='#ffd15a',width=2,dash=(5,4))
    text.window_create('end',window=chart)
    text.insert('end','\nGelb markiert die beste Testspur. Helle Bereiche sind lokale Überschüsse. Die Zeilen entsprechen den Bildern, auch bei Zeitlücken. Eine nach rechts unten verlaufende Struktur kann sich vom Kern entfernen. Prüfe immer Sternspuren und die Originalbilder.')
    text.configure(state='disabled')



def add_frame(text, folder, tag, frame):
    """Show one matched observation without drawing on the source pixels."""
    x0,y0,x1,y1=frame['box']
    text.insert('end',f"Gesamtbild · Aufnahme {frame['n']} von {frame['total']} · {frame['utc']} UTC\n")
    text.insert('end','Türkis umrahmt den Ausschnitt. Die gestrichelte Linie zeigt die Messrichtung ab dem Kometenkopf. Ein Klick öffnet die große Ansicht.\n')
    def panel(parent, field, full):
        filename=('field' if field else 'crop')+tag+'.png'
        img=tk.PhotoImage(file=str(folder/filename))
        if not full:img=img.subsample(2)
        canvas=tk.Canvas(parent,width=img.width(),height=img.height(),highlightthickness=0)
        canvas.photo=img
        canvas.create_image(0,0,image=img,anchor='nw')
        if field:
            sx=img.width()/frame['width']
            sy=img.height()/frame['height']
            canvas.create_rectangle(x0*sx,y0*sy,x1*sx,y1*sy,outline='#54f6e1',width=2)
            points=[p for x,y in frame['trace'] for p in (x*sx,y*sy)]
            canvas.create_line(*points,fill='#ffda78',dash=(6,5),arrow='last',width=2)
        if not full:
            canvas.configure(cursor='hand2')
            canvas.bind('<Button-1>',lambda e:enlarge(field))
        return canvas
    def enlarge(field):
        w=tk.Toplevel(text)
        w.title('Comet Tail · '+('Gesamtbild' if field else 'Originalausschnitt')+' · '+frame['utc']+' UTC')
        w.geometry(f"{min(1300,w.winfo_screenwidth()-80)}x{min(875,w.winfo_screenheight()-120)}")
        w.columnconfigure(0,weight=1)
        w.rowconfigure(0,weight=1)
        c=panel(w,field,True)
        c.configure(scrollregion=(0,0,c.photo.width(),c.photo.height()))
        xs=ttk.Scrollbar(w,orient='horizontal',command=c.xview)
        ys=ttk.Scrollbar(w,orient='vertical',command=c.yview)
        c.configure(xscrollcommand=xs.set,yscrollcommand=ys.set)
        c.grid(row=0,column=0,sticky='nsew')
        xs.grid(row=1,column=0,sticky='ew')
        ys.grid(row=0,column=1,sticky='ns')
        w.bind('<Escape>',lambda e:w.destroy())
    for field in [True,False]:
        if not field:
            text.insert('end',f"Ausschnitt der Einzelaufnahme · {x1-x0} × {y1-y0} Originalpixel\n")
        c=panel(text,field,False)
        c.bind('<MouseWheel>',lambda e:text.yview_scroll(-int(e.delta/120),'units'))
        text.window_create('end',window=c)
        text.insert('end','\n')
    text.insert('end','Beide Ansichten verwenden dieselbe Helligkeitsskala. Nur für die Anzeige verkleinert. Keine Schärfung, keine Hintergrundsubtraktion und kein Stapelbild.\n\n')
    text.window_create('end',window=ttk.Button(text,text=f"Zeitraffer · {frame['total']} Einzelbilder ansehen",
        command=lambda:(desk.night(tag))))
    text.insert('end','\n\n')
    import json
    report=json.loads((folder/'tracks.json').read_text(encoding='utf8'))[tag]
    text.insert('end','Nach der Sternmaskierung\n','head')
    text.insert('end',report['description']+'\nDie Unsicherheit beschreibt nur die Streuung um die Gerade. Im Zeitraffer schaltet S die Ansicht um. Ein Klick in die Grafik öffnet das zugehörige Bild und markiert die gewählte Entfernung.\n\n')
    text.insert('end','Original mit Sternen · Weg-Zeit-Diagramm der gesamten Serie\n','head')


def examples():
    import json
    text=view_report('Beobachtungsbeispiele')
    folder=base/'examples'
    frames=json.loads((folder/"frames.json").read_text(encoding="utf8"))
    for block in json.loads((folder/'examples.json').read_text(encoding='utf8')):
        text.insert('end',block['title']+'\n','head')
        name=block.get('image') or ''
        if name.startswith('sw') and name[2:4] in frames:
            add_frame(text,folder,name[2:4],frames[name[2:4]])
        text.insert('end',block['body']+'\n')
        if block.get('image'):
            photo=tk.PhotoImage(file=str(folder/block['image']))
            text.photos.append(photo)
            text.image_create('end',image=photo)
        text.insert('end','\n\n')
    text.configure(state='disabled')
ttk.Button(p,text='Beobachtungsbeispiele · Winkel und Knoten verstehen',command=lambda:desk.night('18')).grid(row=9,columnspan=3,sticky='ew')
from dashboard import Desk
ttk.Button(p,text='Zurück zur Übersicht',command=lambda:desk.home()).grid(row=10,columnspan=3,sticky='ew')
desk=Desk(root,base,tools,laboratory,examples,fields)
desk.modeltext=data
root.mainloop()
