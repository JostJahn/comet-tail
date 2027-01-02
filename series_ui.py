from pathlib import Path
import tkinter as tk
from tkinter import ttk,messagebox,filedialog
from PIL import Image
import numpy as np
import queue,threading,tempfile,time
import series
from comparison_ui import fmt,headers

class SeriesUI:
    def settings(self):
        if self.importing:return
        if not self.custom and self.tag!='Eigene':return self.repeat()
        if len(self.loaded)<4:return messagebox.showinfo('Comet Tail','Mindestens vier Bilder laden. Für unabhängige Gruppen sind längere Serien sinnvoll.')
        self.stop()
        w=self.page('Eigene Schweifserie')
        box=ttk.Frame(w,padding=14);box.pack(fill='both',expand=True)
        ttk.Label(box,text='Knicke und Verdichtungen · Einstellungen',font=('Segoe UI',13,'bold')).grid(columnspan=2,sticky='w')
        inputs={}
        def entry(k,label):
            i=box.grid_size()[1]
            ttk.Label(box,text=label).grid(row=i,column=0,sticky='w',pady=3)
            e=ttk.Entry(box,width=33);e.grid(row=i,column=1,sticky='ew')
            e.insert(0,self.parameters.get(k,''));inputs[k]=e;e.hint=label
        def note(t):ttk.Label(box,text=t,wraplength=550,justify='left').grid(columnspan=2,sticky='w',pady=6)
        note('Leere Felder verwenden Bildzeiten und automatische Erkennung. Ohne Kometenentfernung werden Winkelgeschwindigkeiten in ″/min angezeigt.')
        entry('center','Koma x y · Vollbild ab links oben, Pixel')
        entry('angle','Schweifwinkel · rechts 0°, unten 90°')
        entry('first','Erste Bildmitte UTC · JJJJ-MM-TT HH:MM:SS')
        entry('step','Abstand in s · überschreibt alle Bildzeiten')
        note('Bei manuellem Takt gilt die Importreihenfolge. Andernfalls sortiert die App nach UTC. JPG ohne Zeitzone benötigt manuelle Zeiten.')
        entry('delta','Beobachter–Komet · AE')
        entry('alpha','Phasenwinkel · Grad')
        entry('sun','Sonne–Komet · AE')
        entry('wind','Sonnenwind an der Erde · km/s')
        note('Optional online. Ein Zielcode sendet Ziel, Station und Zeitraum an JPL Horizons und ersetzt die Geometriewerte. OMNI lädt die Jahresdaten der NASA. Keine Bilder werden übertragen.')
        entry('target','Horizons-Zielcode, z. B. 90004945')
        entry('station','Station · leer für Erdmittelpunkt')
        wind=tk.BooleanVar(value=False)
        ttk.Checkbutton(box,text='OMNI für die mittlere Stunde abrufen',variable=wind).grid(columnspan=2,sticky='w')
        def run():
            opt={k:e.get().strip() for k,e in inputs.items()}
            for k in ('delta','alpha','sun','wind','step','angle','center'):opt[k]=opt[k].replace(',','.')
            opt['count']=self.number();opt['omni']=wind.get();self.parameters=opt;self.home();self.find(opt)
        ttk.Button(box,text='Serie auswerten',command=run).grid(columnspan=2,sticky='ew',pady=6)

    def find(self,opt):
        if self.importing:return
        self.stop();self.importing=True;self.cancel.clear()
        events=queue.Queue();files=list(self.loaded);start=time.monotonic()
        folder=Path(tempfile.mkdtemp(dir=self.temp.name))
        def task():
            try:
                def progress(j,n,name):
                    if self.cancel.is_set():raise InterruptedError('Suche abgebrochen')
                    events.put(('p',(j,n,name)))
                result=series.analyze(files,opt,folder,progress)
                events.put(('ok',result))
            except Exception as e:events.put(('error',str(e)))
        def poll():
            while not events.empty():
                kind,value=events.get()
                if kind=='p':
                    i,n,label=value
                    eta=f' · etwa {(time.monotonic()-start)*(n-i)/i:.0f} s verbleibend' if i and i<n else ''
                    self.status.config(text=f'{i}/{n} · {label}'+eta)
                else:
                    self.importing=False
                    if self.closing:return
                    if self.cancel.is_set():self.status.config(text='Suche abgebrochen');return
                    if kind=='error':
                        self.status.config(text='Auswertung angehalten · '+value)
                        if messagebox.askyesno('Comet Tail · Eigene Serie',value+'\nEinstellungen prüfen?'):self.settings()
                    else:self.result=value;self.directory=folder;self.display_result()
                    return
            self.root.after(150,poll)
        threading.Thread(target=task,daemon=True).start();poll()
    def display_result(self):
        if not self.result:return
        r=self.result;tag='Eigene'
        self.home();self.stop()
        self.data[tag]=r
        self.motion.update(r['motion']);self.widths.update(r['widths'])
        self.custom=False;self.tag=tag
        for b in self.tabs.values():b.config(bg='#24394e')
        self.tracks={q['row'][0]:q for q in r['tracks']}
        self.reset_film()
        self.colors={k:self.palette[j%len(self.palette)] for j,k in enumerate(self.tracks)}
        self.columns(headers,{k:q['row'] for k,q in self.tracks.items()})
        self.bars[5].winfo_children()[0].config(text='Spuren · '+r['units'])
        self.rows=r['frames'];j=len(self.rows)//2
        self.images=[Image.open(self.directory/name).copy() for name in ('field.png',f'raw{j}.png')]
        self.zoom.set(False)
        self.seek.config(to=len(self.rows));self.seek.set(j+1)
        self.own_result.config(state='normal')
        self.still();self.load(j+1);self.all();self.selection()
        self.status.config(text=f"Eigene Serie · {len(self.rows)} Bilder · {r['group']} Gruppen · {len(self.tracks)} Kandidaten · {r['info']['utc']} UTC · Achse {r['info']['angle']}° · "+('manueller Takt' if r['manual'] else 'Bildzeiten')+' · Struktursuche für Korrekturen')
    def describe_result(self):
        r=self.result
        lines=[f"{len(self.tracks)} mögliche Spuren in {len(self.rows)} Bildern.",'Geschwindigkeit in '+r['units']+'.']
        if r.get('stationary'):lines+=[f"{r['stationary']} ortsfeste Kandidaten verworfen."]
        if not self.tracks:lines+=['Keine Spur über mindestens vier Gruppen und drei Einzelmessungen. Zentrum und Winkel prüfen.']
        if r['delta'] is None:lines+=['Für km/s fehlt die Entfernung.']
        else:lines+=[f"Entfernung {fmt(r['delta'])} AE · Phase {fmt(r['alpha'])}°"]
        if r['alpha'] is None:lines+=['Ohne Phase keine axiale Projektion.']
        if r['wind']:
            lines+=[f"Wind an der Erde {fmt(r['wind'])} km/s."]
            if r['lag'] is not None:lines+=[f"Radialer Laufzeitunterschied zur Erde {fmt(r['lag'])} h bei konstantem Wind. Kein lokaler Messwert."]
        else:lines+=['Kein Sonnenwindwert verfügbar.']
        delta=[abs(q['row'][6]) for q in self.tracks.values()]
        if delta:lines+=['Median |Δ| '+fmt(float(np.median(delta)))+' '+r['units']+'.']
        lines+=['Axial entlang der Sonnengegenrichtung. Die Einzelmessungen folgen der Gruppenspur. Reststerne und Fehlzuordnungen sind möglich.']
        self.info.insert('end','\n'.join(lines))
    def export_result(self):
        path=filedialog.asksaveasfilename(defaultextension='.csv',initialfile='Schweifserie.csv')
        if path:
            try:series.export(self.result,path)
            except OSError as e:messagebox.showerror('Comet Tail',str(e))
    def own_rows(self,n=None):
        self.rows=self.result['frames']
        self.variant=('wcs' if self.wcs.get() else 'clean' if self.clean.get() else 'raw')
        if n:self.seek.set(n)
        self.frame()
    def own_sky(self,a):
        y,x=np.ogrid[:a.shape[0],:a.shape[1]]
        u=x/a.shape[1]-.5;v=y/a.shape[0]-.5
        yy,xx=np.mgrid[5:a.shape[0]:12,5:a.shape[1]:12]
        outer=abs(yy-a.shape[0]/2)>95
        Y=yy[outer]/a.shape[0]-.5;X=xx[outer]/a.shape[1]-.5
        A=np.stack([X,Y,X*X,Y*Y,X*Y,np.ones_like(X)],axis=1)
        b=a[yy[outer],xx[outer]]
        co=np.linalg.lstsq(A,np.clip(b,*np.percentile(b,[10,90])),rcond=None)[0]
        return a-np.clip(co[0]*u+co[1]*v+co[2]*u*u+co[3]*v*v+co[4]*u*v,-60,60)
