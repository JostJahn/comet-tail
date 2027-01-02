"""Adjust individual distances at fixed observation times, in memory only."""
import copy
from tkinter import filedialog,messagebox
from series import fit,export
from comparison_ui import fmt

class PointEditor:
    def editor_init(self):
        self.drag=None
        self.history=[]
        self.graph.bind('<ButtonPress-1>',self.begin_move)
        self.graph.bind('<B1-Motion>',self.preview_move)
        self.graph.bind('<ButtonRelease-1>',self.finish_move)
        self.root.bind('<Control-z>',self.undo_move)

    def begin_move(self,e):
        self.drag=None
        if self.custom:return
        nearest=min(self.targets,key=lambda t:(t[0]-e.x)**2+(t[1]-e.y)**2,default=None)
        if nearest and (nearest[0]-e.x)**2+(nearest[1]-e.y)**2<=100:
            x,y,q,j,scale=nearest
            self.stop()
            self.drag=(e.y,q,j,scale,x,y)
            self.seek.set(self.motion[q['row'][0]]['actual'][j][0])

    def preview_move(self,e):
        if not self.drag:return
        start,q,j,scale,x,y=self.drag
        self.graph.delete('guide')
        v=max(0,q['a'][j][1]+scale*(start-e.y))
        self.graph.create_line(x,y,x,y+e.y-start,fill='white',tags='guide')
        self.graph.create_oval(x-5,y+e.y-start-5,x+5,y+e.y-start+5,fill='white',tags='guide')
        self.status.config(text=f"  {q['row'][0]} · Bild {self.seek.get()} · {v:.2f} "+('″' if self.data[self.tag].get('units')=='″/min' else 'km')+' · Loslassen übernimmt · Strg+Z zurück')

    def finish_move(self,e):
        if not self.drag:return
        start,q,j,scale,x,y=self.drag
        self.drag=None
        self.graph.delete('guide')
        if self.custom or self.tracks.get(q['row'][0]) is not q or abs(start-e.y)<2:return
        k=q['row'][0]
        record=self.data[self.tag]
        p=self.motion[k]['actual'][j]
        dx,dy=record['axes'][p[0]-1][2:]
        step=scale*(start-e.y)/record['factors'][p[0]-1]
        self.edit(k,p[0],(p[2]+step*dx,p[3]+step*dy))

    def undo_move(self,event=None):
        if self.custom:return
        for i in reversed(range(len(self.history))):
            record,k,old,motion=self.history[i]
            if record is self.data[self.tag]:
                self.history.pop(i)
                q=self.tracks[k];q.clear();q.update(old)
                self.motion[k]=motion
                if self.tag=='Eigene':record['motion'][k]=motion
                self.refresh_edit(k,'Letzte Änderung zurückgenommen')
                return

    def refresh_edit(self,k,msg):
        q=self.tracks[k]
        self.values[k]=q['row']
        self.tree.item(k,values=[fmt(x) for x in q['row']])
        if self.tag=='Eigene':
            rows=[p for p in self.result['points'] if p[0]!=k]
            for a,(i,_,x,y,d) in zip(q['a'],self.motion[k]['actual']):
                rows.append([k,i,*self.result['frames'][i-1][:2],d,y*472-236,a[1]])
            self.result['points']=rows
        self.selection()
        self.status.config(text='  '+msg)

    def export_example(self):
        path=filedialog.asksaveasfilename(defaultextension='.csv',initialfile='SWAN-'+self.tag+'.csv')
        if not path:return
        points=[]
        for k,q in self.tracks.items():
            for (t,d),(i,_,x,y,p) in zip(q['a'],self.motion[k]['actual']):
                points.append([k,i,self.rows[i-1][0],'SWAN',p,None,d])
        try:export(dict(tracks=list(self.tracks.values()),units='km/s',delta=None,alpha=self.wind[self.tag]['alpha'],wind=self.wind[self.tag]['wind'],lag=self.wind[self.tag]['lag'],points=points),path)
        except OSError as e:messagebox.showerror('CSV',str(e))
