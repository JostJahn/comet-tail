const table=document.querySelector('#series'),options=document.querySelector('#options'),settings=document.querySelector('#settings');
const defaults=()=>names.map((name,i)=>({i,visible:true,wrap:true,w:0}));
let cols=defaults(),sort=0,dir=1,current=0;
try{cols=JSON.parse(localStorage.getItem('comet.swan.columns.v1'))||cols}catch{}
function button(name,action){
 const b=document.createElement('button');b.textContent=name;b.onclick=action;return b
}
function draw(){
 try{localStorage.setItem('comet.swan.columns.v1',JSON.stringify(cols))}catch{}
 options.replaceChildren();
 for(const [j,c] of cols.entries()){
  const line=document.createElement('div'), label=document.createElement('label'), check=document.createElement('input');
  check.type='checkbox';check.checked=c.visible;check.disabled=c.visible&&cols.filter(v=>v.visible).length===1;
  check.onchange=()=>{c.visible=check.checked;draw()};
  label.append(check,names[c.i]);line.append(label);
  for(const d of [-1,1]){
   const b=button(d<0?'←':'→',()=>{cols.splice(j,1);cols.splice(j+d,0,c);draw()});
   b.title=names[c.i]+' verschieben';b.disabled=!cols[j+d];line.append(b)
  }
  let range=document.createElement('input');range.type='range';range.min=48;range.max=320;range.value=c.w||110;
  range.title='Spaltenbreite in Pixeln';range.onchange=()=>{c.w=+range.value;draw()};line.append(range);options.append(line)
 }
 options.append(button('Alle Spalten',()=>{cols.forEach(c=>c.visible=true);draw()}),
 button('Umbruch aller Spalten',()=>{const v=!cols.every(c=>c.wrap);cols.forEach(c=>c.wrap=v);draw()}),
 button('Umbruch der aktuellen Spalte „'+names[current]+'“',()=>{const c=cols.find(c=>c.i===current);c.wrap=!c.wrap;draw()}),
 button('Optimale Verteilung aller sichtbaren Spalten',()=>{cols.forEach(c=>c.w=0);draw()}),
 button('Zurücksetzen',()=>{cols=defaults();sort=0;dir=1;draw()}));
 table.querySelectorAll('thead,tbody').forEach(e=>e.remove());
 rows.sort((a,b)=>dir*(a[sort]-b[sort]));
 const visible=cols.filter(c=>c.visible);
 const fixed=visible.some(c=>c.w);
 table.style.width=fixed?visible.reduce((a,c)=>a+(c.w||110),0)+'px':'100%';
 for(const [j,row] of [names,...rows].entries()){
  const tr=j===0?table.createTHead().insertRow():(table.tBodies[0]||table.createTBody()).insertRow();
  for(const c of visible){
   const cell=document.createElement(j?'td':'th'),i=c.i;
   if(fixed)cell.style.width=(c.w||110)+'px';
   if(!c.wrap)cell.style.whiteSpace='nowrap';
   if(j===0){
    cell.title=tips[i]+'. Anklicken zum Sortieren.';
    cell.setAttribute('aria-sort',sort===i?(dir>0?'ascending':'descending'):'none');
    cell.append(button(names[i]+(sort===i?(dir>0?' ↑':' ↓'):''),()=>{current=i;dir=sort===i?-dir:1;sort=i;draw()}));
    cell.onclick=e=>{if(e.target===cell)cell.querySelector('button').click()};
    cell.oncontextmenu=e=>{e.preventDefault();current=i;settings.open=true;draw();settings.scrollIntoView({block:'nearest'})}
   }else cell.textContent=i===0?row[i]+'.':row[i].toLocaleString('de-DE',{minimumFractionDigits:i>=3?2:0});
   tr.append(cell)
  }
 }
}
document.querySelector('#copy').onclick=async e=>{
 const txt=[...table.rows].map(r=>[...r.cells].map(c=>c.textContent).join('\t')).join('\n');
 try{await navigator.clipboard.writeText(txt);e.target.textContent='Kopiert'}catch{window.prompt('Daten kopieren',txt)}
};
draw()

