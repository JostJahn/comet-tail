(()=>{
 const players=[];
 const pad=i=>String(i).padStart(2,'0');
 for(const el of document.querySelectorAll('.movie')){
  const tag=el.dataset.day, total=Number(el.dataset.count), size=Number(el.dataset.size);
  const get=sel=>el.querySelector(sel);
  const stage=get('.movie-stage'), ring=get('.movie-ring');
  const photo=el.closest('.observation').querySelector('figure:nth-of-type(2) img').cloneNode();
  photo.className='movie-photo';photo.alt='Zeitraffer vom '+tag+'. September 2025';
  const inner=get('.inner'),lens=get('.lens'),shapes=get('.shapes');
  inner.append(photo,ring,get('.reticle'));
  const shapes18={"morphBogen": [[56, 297.08, 318.43, 981, 4.27], [61, 302.99, 316.99, 1002, 4.83], [66, 310.87, 312.54, 1034, 4.67], [71, 315.46, 310.57, 1052, 4.83], [76, 321.9, 307.82, 1077, 4.9], [81, 327.42, 305.46, 1098, 4.32], [86, 332.01, 303.49, 1116, 4.51], [91, 339.37, 300.34, 1144, 5.02], [96, 343.57, 297.46, 1162, 4.61]], "morphLicht": [[46, 216.17, 353.05, 668, 4.9], [51, 219.45, 350.55, 683, 3.76], [56, 222.21, 349.37, 693, 5.28], [61, 234.16, 344.26, 739, 4.42], [66, 239.68, 341.9, 761, 5.19], [71, 241.13, 340.2, 768, 4.06], [76, 241.65, 338.88, 771, 5.34], [81, 246.78, 335.6, 793, 5.35], [86, 253.21, 332.85, 817, 5.64], [91, 256.5, 330.36, 832, 8.14], [96, 263.85, 327.21, 860, 7.61]], "origBogen": [[56, 295.76, 317.91, 977, 3.08], [61, 302.59, 316.07, 1002, 3.5], [66, 311.79, 312.14, 1038, 4.77], [71, 317.3, 309.78, 1059, 5.77], [76, 322.29, 308.73, 1077, 5.83], [81, 326.89, 306.77, 1095, 5.2], [86, 332.41, 304.41, 1116, 5.13], [91, 338.45, 300.74, 1141, 5.2], [96, 342.65, 297.85, 1158, 4.69]], "origLicht": [[46, 279.61, 325.91, 913, 0.55], [51, 230.35, 348.07, 722, 0.53], [56, 228.12, 347.93, 714, 1.47], [61, 243.75, 341.25, 775, 1.52], [66, 242.44, 340.72, 771, 2.01], [71, 241.13, 340.2, 768, 1.81], [76, 240.73, 339.28, 768, 2.25], [81, 248.09, 336.13, 796, 2.2], [86, 252.29, 333.24, 814, 2.25], [91, 256.5, 330.36, 832, 2.07], [96, 263.85, 327.21, 860, 2.06]]};
  function magnify(){
    const z=lens.checked?4:1;
    const q=target!==null?(target-100)/3348:(tag==='21'?.04:.45);
    let [x,y]=tag==='18'?[270/960,326/472]:axis[0].map((v,n)=>v+q*(axis[1][n]-v));
    const offset=v=>Math.min(0,Math.max(1-z,.5-z*v));
    const dx=offset(x),dy=offset(y);
    inner.style.transform='translate('+100*dx+'%,'+100*dy+'%) scale('+z+')';
    if(!shapes)return;
    for(const [cls,kind] of [['.bendmark','Bogen'],['.cloudmark','Licht']]){
      const p=shapes18['morph'+kind].find(r=>r[0]<=i+1&&i+1<r[0]+5);
      const label=get(cls);label.hidden=!p||!shapes.checked||!rows.length;
      if(p){label.style.left=100*(dx+z*p[1]/960)+'%';label.style.top=100*(dy+z*p[2]/472)+'%'}
    }
  }
  lens.onchange=magnify;
  if(shapes){
   shapes.onchange=magnify;
   get('.bend').onclick=async()=>{
    if(loading)return;
    pause();focused=false;target=null;geometry();
    if(key!=='clear'){clean.checked=true;await change()}
    if(rows.length!==total)return;
    shapes.checked=lens.checked=true;mark.checked=false;await show(55);
   };
  }
  const track=get('.movie-seek'), play=get('.play'), mark=get('.mark'), rate=get('select');
  const stamp=get('.movie-stamp'), state=get('.movie-state'), load=get('.movie-load');
  const jump=get('.jump'),prev=get('.prev'),next=get('.next'), zoom=get('.movie-zoom');
  let rows=[];
  let hits=[];
  let i=0, timer=0, busy=false, loading=false, requested=false, revision=0;
  let cache=new Map();
  const clean=get('.clean'), focus=get('.focus-track'), graph=get('.strip');
  const limits=JSON.parse(graph.dataset.focus), axis=JSON.parse(graph.dataset.axis);
  const marker=get('.reticle'), line=get('.timebar'), place=get('.placebar');
  const saved={};
  let key='swan',focused=false,lo=100,hi=3448,first=0,end=total,target=null;
  function geometry(){
   [lo,hi,first,end]=focused?limits:[100,3448,0,total];
   const cleanView=key==='clear';
   const source=(focused?'detail':'plot')+(cleanView?'Clear':'Swan');
   graph.querySelector('img').src=graph.dataset[source];
   get('.extent').textContent='Bild '+(first+1)+' bis '+end;
   if(focus)focus.textContent=focused?'Ganze Nacht':'Spur vergrößern';
   get('.mode-name').textContent=cleanView?'Sternreduziert':'Original mit Sternen';
   get('.mode-help').textContent=cleanView?'Gelb zeigt bei Bedarf die alten Einzelmessungen. Blau kennzeichnet Messlücken.':'Die gelben Kreise zeigen einzelne Treffer der früheren Testgeraden.';
   const ticks=get('.ticks');
   ticks.replaceChildren();
   for(const v of (focused?[lo,lo+100,lo+200,hi]:[100,1000,2000,3000,3448])){
    const tick=document.createElement('span');
    tick.textContent=v;
    tick.style.left=(v-lo)/(hi-lo)*100+'%';
    ticks.append(tick);
   }
   drawHits();
  }
  function drawHits(){
   const dots=get('.dotlayer');dots.replaceChildren();
   if(!mark.checked)return;
   for(const j of hits){
    const d=rows[j][1][2];
    if(j<first||j>=end||d<lo||d>hi)continue;
    const dot=document.createElement('span');
    dot.style.left=(d-lo)/(hi-lo)*100+'%';
    dot.style.top=(j+.5-first)/(end-first)*100+'%';
    dots.append(dot);
   }
  }
  function pointer(){
   line.style.top=(i+.5-first)/(end-first)*100+'%';
   line.hidden=!rows.length;
   place.hidden=marker.hidden=target===null;
   if(target===null)return;
   const f=(target-100)/3348;
   place.style.left=(target-lo)/(hi-lo)*100+'%';
   const [x,y]=axis[0].map((v,n)=>v+(axis[1][n]-v)*f);
   marker.style.left=100*x+'%';marker.style.top=100*y+'%';
   get('.probe').textContent='Bild '+(i+1)+' · Fadenkreuz bei '+Math.round(target)+' Pixeln vom Kopf. Zum Ausblenden doppelklicken.';
  }
  function decode(n){
   if(!cache.has(n)){
    const img=new Image();
    img.src='data:image/png;base64,'+rows[n][2];
    cache.set(n,img);
   }
   if(cache.size>7)cache.delete(cache.keys().next().value);
   return cache.get(n);
  }
  function overlay(){
   pointer();drawHits();magnify();
   const p=rows[i][1];
   ring.hidden=!(mark.checked&&p);
   if(p){
    ring.style.left=p[0]*100+'%';ring.style.top=p[1]*100+'%';
    state.textContent='Kandidat bei '+p[2]+' Pixeln Kernabstand';
   }else state.textContent='Kein gelber Alttreffer im aktuellen Bild';
  }
  function pause(){
   requested=false;busy=false;
   clearTimeout(timer);
   play.textContent=rows.length?'Start':'Zeitraffer starten';
  }
  function schedule(){
   clearTimeout(timer);
   if(busy)timer=setTimeout(()=>show(i+1),1000/Number(rate.value));
  }
  async function show(n){
   if(!rows.length)return;
   if(focused&&busy&&n>=end)n=first;
   if(focused&&(n<first||n>=end)){focused=false;geometry()}
   if(n>=rows.length&&rows.length<total){schedule();return}
   n=(n+rows.length)%rows.length;
   const ticket=++revision,img=decode(n);
   try{await img.decode()}catch(e){if(ticket===revision){pause();load.textContent='Einzelbild nicht lesbar.'}return}
   if(ticket!==revision)return;
   photo.src=img.src;
   i=n;track.value=i+1;
   const time=rows[i][0];
   stamp.textContent='Bild '+(i+1)+' / '+total+' · '+time.slice(8,10)+'.09. '+time.slice(11)+' UTC';
   overlay();
   if(n+1<rows.length)decode(n+1);
   schedule();
  }
  function ready(){
    load.textContent=hits.length+(hits.length===1?' Trefferbild':' Trefferbilder')+' · vollständig geladen';
    clean.disabled=false;
    if(focus)focus.disabled=false;
  }
  function start(){
   for(const p of players)p();
   requested=true;
   play.textContent='Pause';
   if(!rows.length){read();return}
   busy=true;
   schedule();
  }
  function accept(row){
   if(!Array.isArray(row)||row.length!==3||!row[2])throw Error('Frame');
   if(row[1])hits.push(rows.length);
   rows.push(row);
   track.max=rows.length;
   jump.disabled=!hits.length;
   if(rows.length===1){
    for(const c of [prev,next,track])c.disabled=false;
    play.textContent=requested?'Pause':'Start';
    busy=requested;show(0);
   }
  }
  async function read(){
   if(loading||rows.length===total)return;
   loading=true;clean.disabled=true;
   load.textContent='Lade Serie …';
   try{
    if(location.protocol==='file:'){
     await new Promise((ok,fail)=>{
      const s=document.createElement('script');
      s.src='Zeitraffer/'+key+tag+'.js';
      s.onload=()=>{
       try{window[key+tag].frames.forEach(accept);ok()}catch(err){fail(err)}
       finally{delete window[key+tag];s.remove()}
      };
      s.onerror=fail;
      document.head.append(s);
     });
    }else{
     const response=await fetch(key+tag+'.json');
     if(!response.ok)throw Error('Serie');
     if(!response.body){(await response.json()).frames.forEach(accept)}
     else{
      const reader=response.body.getReader(), decoder=new TextDecoder();
      let text='',loaded=0;
      for(;;){
       const {done,value}=await reader.read();
       if(done)break;
       text+=decoder.decode(value,{stream:true});
       const lines=text.split('\n');text=lines.pop();
       for(const line of lines){
        if(!line.startsWith('['))continue;
        accept(JSON.parse(line.replace(/,$/,'')));
       }
       loaded+=value.length;
       load.textContent='Lade Serie · '+Math.min(100,Math.round(loaded*100/(Number(response.headers.get("content-length"))||size)))+' %';
      }
     }
    }
    if(rows.length!==total)throw Error('Fehlende Bilder');
    ready();drawHits();
   }catch(error){
    pause();revision++;
    rows.length=hits.length=0;cache.clear();ring.hidden=true;
    for(const c of [jump,prev,next,track])c.disabled=true;
    play.textContent='Erneut laden';
    load.textContent='Laden fehlgeschlagen. '+(location.protocol==='file:'?'Der Ordner „Zeitraffer“ muss neben dem Bericht liegen.':'Bitte erneut versuchen.');
   }finally{loading=false;clean.disabled=false}
  }
  const go=n=>{pause();show(n)};
  async function change(){
   if(loading)return;
   const n=i;
   pause();revision++;
   if(rows.length===total)saved[key]=rows;
   key=clean.checked?'clear':'swan';
   cache.clear();rows=saved[key]||[];hits=[];
   for(let j=0;j<rows.length;j++)if(rows[j][1])hits.push(j);
   jump.disabled=!hits.length;
   ring.hidden=true;
   if(focus)focus.disabled=true;
   if(rows.length){
     geometry();ready();await show(n);
   }else{
     const was=focused;
     focused=false;geometry();
     await read();
     if(rows.length===total){
       focused=was;geometry();
       await show(n);
     }
   }
  }
  clean.onchange=change;
  if(focus)focus.onclick=async()=>{
    pause();target=null;
    const desired=!focused;
    if(desired&&key!=='clear'){clean.checked=true;await change()}
    if(rows.length!==total)return;
    focused=desired;lens.checked=desired;geometry();
    get('.probe').textContent='Zeit ↓ · Klicke ins Diagramm, um dieselbe Stelle im Foto zu sehen.';
    await show(focused?limits[2]+2:i);
  };
  graph.onclick=async e=>{
    if(loading)return;
    pause();
    const box=graph.getBoundingClientRect();
    const n=Math.min(end-1,first+Math.floor((e.clientY-box.top)/box.height*(end-first)));
    target=lo+Math.max(0,Math.min(1,(e.clientX-box.left)/box.width))*(hi-lo);
    if(!rows.length)await read();
    if(rows.length===total)await show(n);
  };
  graph.ondblclick=()=>{target=null;pointer();get('.probe').textContent='Zeit ↓ · Zum Vergleichen ins Diagramm klicken.'};
  geometry();line.hidden=true;
  players.push(pause);
  play.onclick=()=>requested?pause():start();
  photo.onclick=play.onclick;
  prev.onclick=()=>go(i-1);next.onclick=()=>go(i+1);
  jump.onclick=()=>go(hits.find(n=>n>i)??hits[0]);
  track.oninput=()=>go(Number(track.value)-1);
  mark.onchange=()=>{if(rows.length)overlay()};
  function normal(){
   el.classList.remove('movie-large');
   zoom.textContent='Vollbild';
   if(document.fullscreenElement===el)document.exitFullscreen().catch(()=>{});
  }
  zoom.onclick=async()=>{
   if(document.fullscreenElement===el||el.classList.contains('movie-large')){normal();return}
   try{await el.requestFullscreen()}
   catch{el.classList.add('movie-large')}
   zoom.textContent='Verkleinern';
   zoom.focus();
  };
  document.addEventListener('fullscreenchange',()=>{
   if(!document.fullscreenElement)zoom.textContent='Vollbild';
  });
  document.addEventListener('keydown',e=>{if(e.key==='Escape')normal()});
  el.addEventListener('keydown',e=>{
   if(e.key==='Escape'){el.classList.remove('movie-large');zoom.textContent='Vollbild'}
   if(e.target.matches('input,select,button'))return;
   const targets={ArrowLeft:prev,ArrowRight:next,k:jump,m:mark,s:clean,' ':play};
   if(targets[e.key]){e.preventDefault();targets[e.key].click()}
  });
  document.addEventListener('visibilitychange',()=>{if(document.hidden)pause()});
 }
})();

