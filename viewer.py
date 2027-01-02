import tkinter as tk
from tkinter import ttk,messagebox
from PIL import Image,ImageFilter
import numpy as np,copy,io,base64,json
from pathlib import Path
from tracking import predict,refine,cross
from acceleration import summary
B='#0b131e';P='#142334';F='#e2edf8'
class Viewer:
    def controls17(self):
        self.focusKey=None;self.activepage=None;self.fcache={}
        self.ribbon=tk.Frame(self.shell,bg=P)
        self.ribbon.pack(fill='x',before=self.grid)
        self.wcs=self.check(self.ribbon,'WCS zeitlich',False,self.load)
        self.horizontal=self.check(self.ribbon,'Waagerecht',False,self.frame)
        self.isolate=self.check(self.ribbon,'Isolieren',False,self.frame)
        self.stack=tk.StringVar(value='Aus')
        self.label(self.ribbon,' Stack ').pack(side='left')
        box=ttk.Combobox(self.ribbon,width=12,textvariable=self.stack,state='readonly')
        box.pack(side='left');box.bind('<<ComboboxSelected>>',lambda e:self.frame());self.stackbox=box
        self.label(self.ribbon,' Bilder ').pack(side='left')
        self.count=tk.StringVar(value='5')
        self.spinner=tk.Spinbox(self.ribbon,from_=1,to=31,width=3,textvariable=self.count,command=self.frame)
        self.spinner.pack(side='left');self.spinner.bind('<Return>',lambda e:self.frame())
        self.button(self.ribbon,'Neu messen',self.repeat)
        self.button(self.ribbon,'Struktursuche',self.settings)
        self.button(self.ribbon,'Serie schließen',self.unload)
        self.button(self.ribbon,'Messreihe',self.toggle_tools)
        self.button(self.ribbon,'Modelle',lambda:self.lab())
        self.tip=tk.Label(self.root,bg='#ffe1a3',fg='#11243a',padx=8,pady=5,wraplength=520,justify='left')
        self.root.bind_all('<Enter>',self.hover,add='+')
        self.root.bind_all('<Leave>',lambda e:self.tip.place_forget(),add='+')
        self.root.bind_all('<<MenuSelect>>',self.menuhint,add='+')
        for key,d in [('Left',-1),('Right',1)]:
            self.root.bind_all('<'+key+'>',lambda e,d=d:self.arrow(e,d),add='+')
        self.seek.bind('<Left>',lambda e:self.step(-1) or 'break')
        self.seek.bind('<Right>',lambda e:self.step(1) or 'break')
        self.tree.bind('<ButtonRelease-1>',lambda e:self.focus_row(self.tree.identify_row(e.y)),add='+')
    def arrow(self,e,d):
        if self.grid.winfo_ismapped() and not isinstance(e.widget,(tk.Entry,ttk.Entry,tk.Spinbox,tk.Scale)):
            self.step(d);return 'break'
    def focus_row(self,k):
        if k in self.tracks and not self.custom:
            self.focusKey=k;self.frame()
    def number(self):
        try:return max(1,min(31,int(self.count.get())))
        except ValueError:return 5
    def repeat(self):
        if self.custom:return self.settings()
        k=self.currentkey()
        if not k:return self.status.config(text='  Keine positive Spur zur Nachmessung.')
        q=self.tracks[k];r=self.data[self.tag];m=self.motion[k]
        if 'peaks' not in r:return self.status.config(text='  Älteres Projekt. Bitte die Originale neu auswerten.')
        try:hits,spread,rev=refine(q,r,m,self.number())
        except ValueError as ex:return self.status.config(text='  '+str(ex))
        self.history.append((r,k,copy.deepcopy(q),copy.deepcopy(m)))
        old=q['row'][1];before=q['row'][2]
        m['actual']=hits;q['edited']=[];self.recalc(k)
        q['star']=spread;q['reverse']=rev
        self.refresh_edit(k,f"{k} · {old} → {len(hits)} Punkte · {before:.2f} → {q['row'][2]:.2f} · neu bewertet · Strg+Z zurück")
    def currentkey(self):
        keys=self.tree.selection()
        return self.focusKey if self.focusKey in keys else next((k for k in keys if k in self.tracks),next(iter(self.tracks),None))
    def reset_film(self):
        self.stack.set('Aus');self.fcache={};self.focusKey=None
        self.stackbox.configure(values=['Aus','Mittelwert',*self.tracks])
    def unload(self):
        if self.importing:return
        if not self.loaded and not self.result:return self.status.config(text='  Keine eigene Serie geöffnet. Archivbeispiele bleiben verfügbar.')
        if not messagebox.askyesno('Serie schließen','Eigene Bilder und Ergebnis aus der Ansicht entfernen? Ungesicherte Änderungen gehen verloren. Dateien bleiben erhalten.'):return
        self.stop();self.loaded=[];self.result=None;self.data.pop('Eigene',None);self.history=[]
        self.own.config(state='disabled',text='Eigene Bilder');self.own_result.config(state='disabled')
        self.night('18')
    def page(self,title):
        self.home();self.stop()
        self.grid.pack_forget();self.ribbon.pack_forget();self.bar.pack_forget()
        a=self.activepage=tk.Frame(self.shell,bg=B);a.pack(fill='both',expand=True)
        nav=tk.Frame(a,bg=P);nav.pack(fill='x')
        self.button(nav,'← Zeitraffer',self.home);self.button(nav,'Messreihe',self.toggle_tools)
        self.button(nav,'Modelle',lambda:self.lab())
        self.label(nav,'   '+title,True).pack(side='left')
        return a
    def show_tools(self):
        page=self.page('Messreihe')
        self.tools.pack(in_=page,fill='both',expand=True)
        k=self.currentkey() if not self.custom else None
        if k:
            r=self.data[self.tag];q=self.tracks[k]
            self.modeltext.delete('1.0','end')
            self.modeltext.insert('end','\n'.join(f'{a[0]:.4f};{p[4]:.6f};0' for a,p in zip(q['a'],self.motion[k]['actual'])))
            for e,v in zip(self.fields,[r.get('per',r['factors'][0]*206264.806/(149597870.7*r.get('delta',1))) if r.get('delta') else 1,r.get('delta') or r['factors'][0]*206264.806/149597870.7,r.get('wind') or 400]):
                e.delete(0,'end');e.insert(0,str(v))
            self.status.config(text='  '+k+' · Abstände im Messraster · Winkel 0 ist ein Platzhalter')
    def getim(self,i):
        key=(self.variant,i)
        if key not in self.fcache:
            if len(self.fcache)>38:self.fcache.pop(next(iter(self.fcache)))
            if self.tag=='Eigene':
                p=self.directory/f'{self.variant}{i}.png'
                if not p.exists():p=self.directory/f'clean{i}.png'
                im=Image.open(p).convert('L')
            else:im=Image.open(io.BytesIO(base64.b64decode(self.rows[i][2]))).convert('L')
            self.fcache[key]=im
        return self.fcache[key]
    def movie(self,n):
        r=self.data[self.tag];i=n-1;im=self.getim(i);W,H=im.size
        u,v,dx,dy=r['axes'][i];angle=np.arctan2(dy*H,dx*W)
        c,s=np.cos(angle),np.sin(angle)
        st=self.stack.get();rot=self.horizontal.get() or self.isolate.get() or st!='Aus'
        A=np.array([[c,-s],[s,c]]) if rot else np.eye(2)
        origin=np.array([u*W,v*H])
        w,h=(round(np.hypot(W,H)),min(H,150 if self.isolate.get() else 300)) if rot else (W,H)
        offset=origin-A@np.array([.055*w,h/2]) if rot else np.zeros(2)
        self.toSource=np.diag([1/W,1/H])@A@np.diag([w,h]);self.zero=offset/[W,H]
        inv=np.linalg.inv(self.toSource)
        marks=[]
        for k,q in self.tracks.items():
            m=self.motion[k]
            if not m['actual']:continue
            if 'seconds' in r:p,est=predict(q,r,m,i)
            else:
                p=next((p for p in m['actual'] if p[0]==n),None);est=False
                if not p:continue
            x,y=inv@(p[2:4]-self.zero)
            marks.append((k,x,y,est))
        self.marks=marks;self.normal=np.array([0,1.]) if rot else np.array([-s,c])
        if not rot:return im
        ids=[i];speed=0
        if st!='Aus' and self.tracks and 'seconds' in r:
            count=min(len(self.rows),self.number());j=max(0,min(i-count//2,len(self.rows)-count))
            ids=range(j,j+count)
            speed=np.mean([q['row'][2] for q in self.tracks.values()]) if st=='Mittelwert' else self.tracks[st]['row'][2]
            if r.get('units')=='″/min':speed/=60
        layers=[]
        for j in ids:
            shift=0 if j==i else speed*(r['seconds'][j]-r['seconds'][i])/r['factors'][j]
            off=offset+np.array([dx*W,dy*H])*shift
            mat=np.column_stack([A,off]).ravel()
            trans=self.getim(j).transform((w,h),Image.Transform.AFFINE,mat,Image.Resampling.BILINEAR)
            layers.append(np.asarray(trans,dtype='f'))
        a=np.mean(layers,axis=0)
        if self.isolate.get():
            bg=np.median(np.vstack((a[:20],a[-20:])),axis=0)
            a=np.clip(a-bg+40,0,255)
        return Image.fromarray(a.astype('uint8'))
    def menu_hint(self,t):
        if t.endswith('.09.'):return 'Vermessene SWAN-Beispielnacht vom '+t+'2025 anzeigen. Eigene Daten bleiben geladen.'
        if t.startswith('Eigene'):return 'Dateiliste der importierten Aufnahmen mit der WCS-Lösung ansehen.'
        for a,b in TIPS.items():
            if t==a or t.startswith(a+' '):return b
        return t+' · im aktuellen Arbeitsbereich anzeigen.'
    def menuhint(self,e):
        if isinstance(e.widget,tk.Menu):
            i=e.widget.index('active')
            if i is not None:self.status.config(text='  '+self.menu_hint(e.widget.entrycget(i,'label')))
    def hover(self,e):
        w=e.widget
        if not isinstance(w,(tk.Button,tk.Checkbutton,tk.Scale,tk.Canvas,ttk.Treeview,tk.Spinbox,ttk.Button,ttk.Entry,ttk.Checkbutton,tk.Text,ttk.Combobox)):return
        if isinstance(w,tk.Canvas):
            if w not in [self.graph,self.field,self.film,self.crop]:return
            text={self.film:'Marke ziehen. Umschalt+Klick setzt, Rechtsklick entfernt. Pfeile wechseln das Bild.',self.graph:'Runde Messpunkte senkrecht ziehen. Die Zeit bleibt fest. Strg+Z macht eine Änderung rückgängig.',self.field:'Das Rechteck zeigt den Filmausschnitt im Gesamtbild.',self.crop:'Einzelbild ohne Markierungen. Doppelklick für Vollbild.'}[w]
        elif w==self.tree:text='Zeile wählt das Lupenziel. Strg oder Umschalt vergleicht mehrere Spuren. Alle Marken bleiben im Film.'
        elif w==self.spinner:text='1–31 Bilder für Stack, neue Gruppen und zeitliche Bestätigung bei Neu messen.'
        elif w==self.stackbox:text='Schweif auf die gewählte Spur oder den Mittelwert aller positiven Geschwindigkeiten ausrichten und mitteln.'
        elif w in self.levels:text=['Kontrast um den Hintergrund erhöhen.','Gamma hellt schwache Signale auf.','Helligkeit verschieben.'][self.levels.index(w)]+' Nur Anzeige.'
        elif w==self.seek:text='Aufnahme auswählen. Links und rechts gehen ein Bild weiter.'
        elif w==self.fps:text='Anzahl der Aufnahmen pro Sekunde. Pfeile wechseln exakt ein Bild.'
        elif isinstance(w,ttk.Entry):text=getattr(w,'hint','Modellparameter gemäß Beschriftung eingeben.')
        elif isinstance(w,tk.Text):text='Messwerte und Modellvergleich. ΔBIC über 6 spricht für das komplexere Modell.' if w==self.info else 'Messreihe in Sekunden, Pixeln und Grad.'
        else:text=self.menu_hint(str(w.cget('text')))
        def show():
            if not w.winfo_exists() or self.root.winfo_containing(*self.root.winfo_pointerxy())!=w:return
            x,y=self.root.winfo_pointerxy();x-=self.root.winfo_rootx();y-=self.root.winfo_rooty()
            self.tip.config(text=text);self.tip.place(x=max(0,min(x,self.root.winfo_width()-self.tip.winfo_reqwidth()-10)),y=y+24 if y<self.root.winfo_height()-85 else y-62);self.tip.lift()
            self.root.after(3800,self.tip.place_forget)
        self.root.after(550,show)
TIPS={'Gelöste FITS-Kopie speichern':'Speichert das gewählte Bild mit Himmelskoordinaten (WCS) im FITS-Kopf. Das Original bleibt unverändert.',
'Neu messen':'Sucht entlang der aktuellen Geraden erneut nach passenden Bildmerkmalen, auch außerhalb der bisherigen Spur. Prüft Sterne und Gegenrichtung.',
'WCS zeitlich':'Zieht ortsfeste kompakte Quellen ab, die über mehrere Bilder am gleichen Himmelsort liegen. Vorrang vor räumlichem Filter.',
'Isolieren':'Dreht den Schweif, beschneidet den Streifen und zieht den seitlichen Hintergrund ab.',
'Waagerecht':'Dreht die Schweifachse nach rechts. Stack und Isolation aktivieren die Drehung automatisch.',
'Marken':'Alle Positionen. Durchgezogen bedeutet gemessen, gestrichelt bedeutet geschätzt.',
'Nur Messungen':'Messpunkte im Film hervorheben. Vorhersagen bleiben gestrichelt.',
'Serie schließen':'Entfernt nur die eigene Serie aus der Sitzung. Quelldateien bleiben erhalten.',
'Messreihe':'Übernimmt die gewählte Spur in die Rechentabelle.',
'Modelle':'Öffnet die Modellrechnung und übernimmt die geladenen FITS.',
'Struktursuche':'Neue Suche in einer eigenen Serie. Im Archiv führt Neu messen die Suche entlang einer Spur aus.',
'Projekt öffnen':'Gespeicherte Messungen und Ansichten aus einer CTail-Datei laden.',
'Projekt speichern':'Speichert die aktive Nacht mit Korrekturen und Bildansichten.',
'Messwerte exportieren':'CSV mit Einzelwerten, Gruppen und Beschleunigung sichern.',
'FITS / JPG laden':'Eine zusammengehörige Beobachtungsreihe laden und fehlende WCS-Lösungen ergänzen.',
'▶':'Wiedergabe starten oder pausieren.','‹':'Vorige Aufnahme (Pfeil links).','›':'Nächste Aufnahme (Pfeil rechts).',
'⛶':'Teilfenster vergrößern. Esc führt zurück.','CSV':'Messwerte und Modellvergleich als Tabelle speichern.',
'Sterne reduzieren':'Räumlicher Sternfilter für die Anzeige.','Vignette':'Geschätzten Hintergrundverlauf für die Ansicht ausgleichen.',
'Alle':'Alle Spuren im Diagramm vergleichen.','Einzel':'Nur die erste ausgewählte Spur im Diagramm zeigen.',
'Neutral':'Anzeige ohne zusätzliche Kontraständerung.','Schweif':'Höherer Kontrast für schwache Schweifstrukturen.',
'Stopp':'Laufende eigene Analyse oder ASTAP-Aufruf abbrechen.','Ergebnis':'Letzte Messung der eigenen Serie anzeigen.',
'4×':'Vierfach vergrößern. Eine andere Tabellenzeile wechselt das Lupenzentrum.'}

TIPS.update({'Film':'Im pausierten Film eine gemessene Marke ziehen. Shift setzt einen Punkt. Rechtsklick löscht ihn.',
'Messpunkt zurücksetzen':'Nimmt die letzte Korrektur oder komplette Nachmessung dieser Serie zurück.',
'Messpunkte verschieben':'Zeigt die Bedienung der Marker und des Weg-Zeit-Diagramms.',
'Import abbrechen':'Beendet den laufenden Import und nur den eigenen Solver.',
'Beenden':'Schließt Comet Tail. Änderungen vorher mit Strg+S sichern.',
'Übersicht':'Zurück zu allen sechs Teilfenstern der aktiven Serie.',
'Alle Strukturen':'Geschwindigkeiten aller Kandidaten im Diagramm vergleichen.',
'Eine Struktur':'Nur die ausgewählte Kurve zeigen. Filmpositionen bleiben sichtbar.',
'Knicke und Verdichtungen suchen':'Eigene Aufnahmen gruppieren. Im Archiv die gewählte Spur erneut prüfen.',
'Ergebnis der eigenen Serie':'Vom Archiv zur zuletzt berechneten eigenen Beobachtung wechseln.',
'Geladene FITS-Serie auswerten':'Koma und Schweif der eigenen WCS-Aufnahmen prüfen. Für Beispiele die Messreihe anzeigen.',
'Messreihen und Modelle':'Übernimmt die Abstände der ausgewählten Struktur in die Messreihe.',
'SWAN-Beispiele':'Zu den fünf vorbereiteten Nächten zurückkehren.',
'Bedienung':'Erklärt Navigation, Nachmessung, Stack und Projekte.',
'Methodik':'Öffnet die lokale Dokumentation zu den Messverfahren.',
'ASTAP prüfen':'Prüft den lokalen Sternfeldlöser für FITS und JPG ohne WCS.',
'Info':'Zeigt die Programmversion und den Autor.',
'FITS-Analyse':'Geladene FITS im Modellbereich verwenden. Bei Beispielen die Messreihe zeigen.',
'＋ FITS / JPG laden':'Eine zusammengehörige Serie als eigenen Arbeitsbereich öffnen.',
'Messpunkte betonen':'Verstärkt die durchgezogenen Markierungen. Prognosen bleiben gestrichelt.',
'Zeit­raffer':'Zur aktiven Serie zurückkehren.',
'Serie auswerten':'Verwendet alle in der Dateiliste geladenen Bilder und die eingestellten Parameter.',
'Berechnen':'Wertet die eingetragenen Messpunkte aus.',
'Wind und Spiraljet berechnen':'Simuliert die Bewegung mit den eingegebenen Wind- und Kometenvektoren.',
'Masterdark':'Optional ein Dunkelbild zur Korrektur des Detektors auswählen.',
'Korrigiertes Masterflat':'Optional die korrigierte Aufnahme einer gleichmäßig beleuchteten Fläche laden.'})
