"""Film coordinates, editable tracks and portable analysis snapshots."""
import json, tempfile, zipfile, os, copy
from pathlib import Path
from datetime import datetime
import numpy as np
from tkinter import filedialog,messagebox
from series import fit

class FilmEditor:
    def film_init(self):
        self.grabbed=None
        self.film.bind('<Button-1>',self.film_start)
        self.film.bind('<B1-Motion>',self.film_drag)
        self.film.bind('<ButtonRelease-1>',self.film_end)
        self.film.bind('<Shift-Button-1>',lambda e:self.place(e,True))
        self.film.bind('<Button-3>',self.remove_point)
        self.root.bind('<Control-s>',lambda e:self.save_project())
        self.root.bind('<Control-l>',lambda e:self.open_project())

    def position(self,e):
        if self.custom or not hasattr(self,'rect'):return
        x,y,w,h,z,l,t=self.rect
        if not (x<=e.x<=x+w and y<=e.y<=y+h):return
        return self.zero+self.toSource@np.array([(e.x-x)/w/z+l,(e.y-y)/h/z+t])

    def near(self,e):
        if self.position(e) is None:return
        x,y,w,h,z,l,t=self.rect
        choices=[]
        for k in self.tree.selection():
            if k not in self.tracks:continue
            for i,_,a,b,_ in self.motion[k]['actual']:
                if i!=self.seek.get():continue
                a,b=np.linalg.solve(self.toSource,np.array([a,b])-self.zero)
                dx=abs(x+w*z*(a-l)-e.x)
                dy=abs(y+h*z*(b-t)-e.y)
                gap=h*z*self.widths[k]/472
                nx,ny=self.normal
                vx=e.x-x-w*z*(a-l);vy=e.y-y-h*z*(b-t)
                choices.append((np.hypot(vx*ny-vy*nx,max(0,abs(vx*nx+vy*ny)-gap-32)),k))
        if choices and min(choices)[0]<24:return min(choices)[1]

    def film_start(self,e):
        self.stop()
        key=self.near(e)
        if key:self.grabbed=(key,e.x,e.y,self.seek.get(),self.tag)
        elif not self.custom:self.status.config(text='  Messmarke ziehen · Umschalt+Klick zum Setzen · Rechtsklick zum Löschen')

    def film_drag(self,e):
        if not self.grabbed:return
        self.film.delete('cursor')
        self.film.create_oval(e.x-7,e.y-7,e.x+7,e.y+7,outline='white',tags='cursor')

    def film_end(self,e):
        self.film.delete('cursor')
        if not self.grabbed:return
        k,x,y,i,tag=self.grabbed;self.grabbed=None
        if i!=self.seek.get() or tag!=self.tag or abs(x-e.x)+abs(y-e.y)<3:return
        _,_,w,h,z,_,_=self.rect
        p=next(p for p in self.motion[k]['actual'] if p[0]==i)
        self.edit(k,i,np.array(p[2:4])+self.toSource@np.array([(e.x-x)/w/z,(e.y-y)/h/z]))

    def place(self,e,add):
        pos=self.position(e)
        if pos is not None:
            self.stop()
            keys=self.tree.selection()
            if len(keys)!=1:self.status.config(text='  Zum Setzen genau eine Spur auswählen.')
            else:self.edit(keys[0],self.seek.get(),pos)
        return 'break'

    def remove_point(self,e):
        self.stop()
        k=self.near(e)
        if k:self.edit(k,self.seek.get(),None)

    def edit(self,k,i,pos):
        r=self.data[self.tag];q=self.tracks[k];m=self.motion[k]
        pts=m['actual']
        if pos is None and len(pts)<=3:
            self.status.config(text='  Drei Messpunkte müssen erhalten bleiben.');return
        if not r.get('factors'):
            self.status.config(text='  Kein Maßstab für diese Messung.');return
        if pos is not None:
            u,v=pos
            x0,y0,dx,dy=r['axes'][i-1]
            ratio=r.get('aspect',960/472)**2
            x=((u-x0)*dx*ratio+(v-y0)*dy)/(dx*dx*ratio+dy*dy)
            if not (0<=u<=1 and 0<=v<=1 and x>0):
                self.status.config(text='  Position außerhalb des Schweifbereichs.');return
        self.history.append((r,k,copy.deepcopy(q),copy.deepcopy(m)))
        self.history=self.history[-100:]
        pts[:]=[p for p in pts if p[0]!=i]
        if pos is not None:pts.append([i,i,u,v,x])
        pts.sort()
        q['edited']=sorted(set(q.get('edited',[]))|{i})
        self.recalc(k)
        if q['row'][2]<=0:
            self.undo_move();self.status.config(text='  Nichtpositive Bewegung verworfen.');return
        self.refresh_edit(k,'Messung geändert · Strg+Z zurück · Strg+S Projekt speichern')

    def recalc(self,k):
        r=self.data[self.tag];q=self.tracks[k];m=self.motion[k]
        t0=datetime.fromisoformat(self.rows[0][0])
        times=[(datetime.fromisoformat(p[0])-t0).total_seconds() for p in self.rows]
        q['a']=[[times[i-1],x*r['factors'][i-1]] for i,_,u,v,x in m['actual']]
        v,se,q['la']=fit(q['a'])
        if r.get('units')=='″/min':v*=60;se*=60
        row=q['row']
        if row[7] is not None:
            if 'projection' not in q:q['projection']=row[7]/row[2] if row[2] else 1
            row[7]=v*q['projection']
        row[1:4]=[len(q['a']),v,se];row[6]=v-row[4]
        q['star']=q['reverse']=None
        q.pop('model',None);q.pop('summary',None)
        actual={p[0]:p for p in m['actual']}
        m['smooth']=[]
        for i in range(min(actual),max(actual)+1):
            ids=sorted(actual,key=lambda j:abs(times[j-1]-times[i-1]))[:7]
            dt=np.array([times[j-1]-times[i-1] for j in ids])
            xy=np.linalg.lstsq(np.stack([np.ones_like(dt),dt],axis=1),np.array([actual[j][2:] for j in ids]),rcond=None)[0][0]
            m['smooth'].append([i,i,*xy.tolist()])

    def save_project(self):
        if self.custom:return messagebox.showinfo('Projekt','Zunächst die Struktursuche starten.')
        path=filedialog.asksaveasfilename(defaultextension='.ctail',filetypes=[('Comet Tail','*.ctail')])
        if not path:return
        try:
            r=self.data[self.tag]
            state=dict(version=1,tag=self.tag,result=r,selection=list(self.tree.selection()),frame=self.seek.get(),
                       motion={k:self.motion[k] for k in self.tracks},widths={k:self.widths[k] for k in self.tracks})
            with tempfile.NamedTemporaryFile(dir=Path(path).parent,delete=False) as tmp:name=tmp.name
            with zipfile.ZipFile(name,'w') as archive:
                archive.writestr('state.json',json.dumps(state,allow_nan=False),compress_type=zipfile.ZIP_DEFLATED)
                if self.tag=='Eigene':
                    for fn in self.members(len(r['frames'])):archive.write(self.directory/fn,fn) if (self.directory/fn).exists() else None
            os.replace(name,path)
            self.status.config(text='  Projekt gesichert · '+path)
        except Exception as e:messagebox.showerror('Speichern',str(e))

    @staticmethod
    def members(n):
        yield 'field.png'
        for i in range(n):
            for variant in ('raw','clean','wcs'):yield f'{variant}{i}.png'

    def open_project(self):
        if self.importing:return
        path=filedialog.askopenfilename(filetypes=[('Comet Tail','*.ctail')])
        if not path:return
        try:
            self.stop()
            with zipfile.ZipFile(path) as archive:
                if archive.getinfo('state.json').file_size>64000000:raise ValueError('Projekt zu groß')
                s=json.loads(archive.read('state.json'))
                tag=s['tag'];r=s['result']
                r['tracks']=[q for q in r['tracks'] if q['row'][2]>0 and q['row'][4]>0]
                ids={q['row'][0] for q in r['tracks']}
                s['selection']=[k for k in s['selection'] if k in ids]
                if 'points' in r:r['points']=[p for p in r['points'] if p[0] in ids]
                if 'seconds' not in r and tag!='Eigene':
                    for k in ('seconds','skyOffsets','peaks','kinds'):
                        if k in self.data[tag]:r[k]=self.data[tag][k]

                if s['version']!=1 or tag not in [*self.tabs,'Eigene']:raise ValueError('Unbekanntes Format')
                if tag=='Eigene':
                    folder=Path(tempfile.mkdtemp(dir=self.temp.name))
                    for fn in self.members(len(r['frames'])):
                        if fn.startswith('wcs') and fn not in archive.namelist():continue
                        if archive.getinfo(fn).file_size>8000000:raise ValueError('Bild zu groß')
                        (folder/fn).write_bytes(archive.read(fn))
                    self.result=r;self.directory=folder;self.display_result()
                else:
                    self.data[tag]=r
                    self.motion.update(s['motion']);self.widths.update(s['widths'])
                    self.night(tag)
                self.tree.selection_set(*s['selection']);self.seek.set(s['frame']);self.selection()
                self.status.config(text='  Projekt geöffnet · '+path)
        except Exception as e:messagebox.showerror('Projekt öffnen',str(e))
