from pathlib import Path
exec(Path('app.py').read_text(encoding='utf8').replace('root.mainloop()', '''
assert len(book.tabs())==6
total=0
for page in book.tabs()[1:]:
    book.select(page)
    root.update()
    w=root.nametowidget(page)
    for box in w.winfo_children():
        for tree in box.winfo_children():
            if isinstance(tree,ttk.Treeview):
                c=next(x for x in w.winfo_children() if isinstance(x,tk.Canvas))
                for k in tree.get_children():
                    tree.selection_set(k)
                    root.update()
                    assert len(c.find_all())>22
                    total+=1
assert total==31
print(total,'OK')
root.destroy()
'''))
