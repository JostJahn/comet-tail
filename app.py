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
root.title('Comet Tail 0.1.0 · Messreihen')
base=Path(__file__).parent
root.iconbitmap(str(base/'comet.ico'))
p=ttk.Frame(root,padding=18)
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
data=tk.Text(p,width=65,height=10)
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
root.mainloop()
