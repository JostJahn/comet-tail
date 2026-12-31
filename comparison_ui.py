import tkinter as tk
from tkinter import ttk
import json,os

headers=['Spur','Bilder','Einzel','SE Einzel','Gruppe','SE Gruppe','Δ v','Axial Einzel','Axial Gruppe']
def fmt(x):
    return '—' if x is None else str(x) if not isinstance(x,float) else f'{x:.2f}'.replace('.',',')

def observations(book,folder,play):
    for day,m in json.loads((folder/'comparison.json').read_bytes()).items():
        page=ttk.Frame(book,padding=10)
        book.add(page,text=f'SWAN · {day}.09.')
        panel(page,folder,day,m,play)
        if day=='18':book.select(page)

def panel(page,folder,day,m,play):
    tracks={q['row'][0]:q for q in m['tracks']}
    bar=ttk.Frame(page)
    bar.pack(fill='x')
    ttk.Label(bar,text=f'C/2025 R2 · X09   |   {day}. September 2025   |   {m["start"]} UTC',font=('Segoe UI',12,'bold')).pack(side='left')
    ttk.Button(bar,text='Zeitraffer',command=lambda:play(day)).pack(side='right')
    ttk.Button(bar,text='CSV · alle Nächte',command=lambda:os.startfile(folder/'Vergleich.csv')).pack(side='right')
    if not tracks:
        ttk.Label(page,text='Keine passende Formspur. Eine Geschwindigkeit lässt sich hier nicht bestimmen.').pack(pady=32)
        return
    info=tk.StringVar()
    ttk.Label(page,textvariable=info,font=('Segoe UI',11,'bold')).pack(anchor='w',pady=4)
    c=tk.Canvas(page,bg='#081e38',height=230,highlightthickness=0)
    c.pack(fill='both',expand=True)
    ttk.Label(page,text='● Einzelbilder und Gerade (türkis)     □ Gruppen und frühere Gerade (gelb)     |     Steiler nach rechts oben bedeutet schneller vom Kern weg.').pack(anchor='w')
    ttk.Label(page,text='Zeile wählen · Werte in km/s · SE = formaler Standardfehler · Δ v = Einzel − Gruppe · Axial = Modell entlang der Sonnengegenrichtung').pack(anchor='w',pady=4)
    box=ttk.Frame(page)
    box.pack(fill='x')
    tree=ttk.Treeview(box,columns=headers,show='headings',height=min(8,len(tracks)),selectmode='browse')
    scroll=ttk.Scrollbar(box,command=tree.yview)
    tree.configure(yscrollcommand=scroll.set)
    scroll.pack(side='right',fill='y')
    tree.pack(fill='x',expand=True)
    def order(i,rev=False):
        keys=list(tracks)
        def val(k):return tracks[k]['row'][i]
        valid=[k for k in keys if val(k)!=None]
        for j,k in enumerate(sorted(valid,key=val,reverse=rev)+[k for k in keys if val(k)==None]):tree.move(k,'',j)
        tree.heading(headers[i],command=lambda:order(i,not rev))
    for i,h in enumerate(headers):
        tree.heading(h,text=h,command=lambda i=i:order(i))
        tree.column(h,width=102,minwidth=56,anchor='e' if i else 'w')
    for k,q in tracks.items():tree.insert('','end',iid=k,values=list(map(fmt,q['row'])))
    tree.selection_set(next(iter(tracks)))
    def plot(*args):
        if not tree.selection():return
        q=tracks[tree.selection()[0]]
        k,n,v,se,g,sg,d,*_=q['row']
        info.set(k+'   |   '+(f'{n} Einzelbilder · {fmt(v)} ± {fmt(se)}' if n else 'Keine Einzelmessung')+f'    |    Gruppe {fmt(g)} ± {fmt(sg)} km/s    |    Δ {fmt(d)} km/s')
        c.delete('all')
        width,height=c.winfo_width()-110,c.winfo_height()-86
        if width<50 or height<25:return
        x,y=zip(*(q['a']+q['b']+q['la']+q['lb']))
        def xy(p):return 80+width*(p[0]-min(x))/(max(x)-min(x)),36+height*(max(y)-p[1])/(max(y)-min(y))
        def label(x,y,t):c.create_text(x,y,text=t,fill='white')
        label(125,14,'Kernabstand (1.000 km)')
        label(80+width/2,height+73,'Minuten ab Serienbeginn')
        for i in range(6):
            f=i/5
            z=36+height*f
            c.create_line(80,z,80+width,z,fill='#345472')
            label(40,z,fmt((max(y)-f*(max(y)-min(y)))/1000))
            label(80+width*f,height+53,fmt((min(x)+f*(max(x)-min(x)))/60))
        for a,color in [('b','#ffd36a'),('a','#52ebdc')]:
            if q['l'+a]:c.create_line(*[v for p in q['l'+a] for v in xy(p)],fill=color,width=2,dash=(7,5) if a=='b' else ())
            for p in q[a]:
                u,w=xy(p)
                if a=='a':c.create_oval(u-3,w-3,u+3,w+3,fill=color,outline='#081e38')
                else:c.create_rectangle(u-5,w-5,u+5,w+5,outline=color,width=2)
    c.bind('<Configure>',plot)
    tree.bind('<<TreeviewSelect>>',plot)
    ttk.Label(page,text='Die Einzelbildsuche folgt der Gruppenspur. Ähnliche Werte sind kein unabhängiger Nachweis. Negative Werte bedeuten Bewegung zum Kern.').pack(anchor='w',pady=4)
