(()=>{
const catalog=DATA_HERE;
const names=['Spur','Bilder','Einzel','SE Einzel','Gruppe','SE Gruppe','Δ v','Axial Einzel','Axial Gruppe'];
const tips=['Kennung der Form, K für Knick und V für Verdichtung','Zahl der verwendeten Einzelaufnahmen','Steigung der Einzelmessungen in km/s','Formaler Standardfehler der Einzelbildsteigung in km/s','Bisherige Steigung aus Gruppen in km/s','Formaler Standardfehler der Gruppensteigung in km/s','Einzel minus Gruppe in km/s','Einzelwert entlang der Sonnengegenrichtung in km/s','Bisheriger Gruppenwert entlang der Sonnengegenrichtung in km/s'];
const by=id=>document.getElementById(id), rows=[],fmt=x=>x==null?'—':x.toLocaleString('de-DE',{minimumFractionDigits:2,maximumFractionDigits:2});
const pick=by('trackPick'),chart=by('distancePlot'),tabs=by('nightTabs');
let night;
function plot(){
 const q=night.tracks[pick.selectedIndex];
 if(!q)return;
 const [k,n,v,se,g,sg,d]=q.row;
 by('fitText').textContent=k+'  ·  '+(n?n+' Einzelbilder mit '+fmt(v)+' ± '+fmt(se):'Keine Einzelmessung')+'  ·  Gruppe '+fmt(g)+' ± '+fmt(sg)+' km/s  ·  Δ '+fmt(d)+' km/s';
 const pts=[...q.a,...q.b,...q.la,...q.lb],xs=pts.map(p=>p[0]),ys=pts.map(p=>p[1]);
 const x0=Math.min(...xs),x1=Math.max(...xs),y0=Math.min(...ys),y1=Math.max(...ys);
 const W=Math.max(270,chart.clientWidth),w=W-92,h=240;
 chart.setAttribute('viewBox','0 0 '+W+' 336');
 const X=x=>65+w*(x-x0)/(x1-x0),Y=y=>38+h*(y1-y)/(y1-y0);
 let svg='<text x="4" y="16">Kernabstand (1.000 km)</text><text x="'+(W/2)+'" y="329" text-anchor="middle">Minuten ab Serienbeginn</text>';
 const ticks=W<500?3:6;
 for(let i=0;i<=ticks;i++){
   const f=i/ticks,z=38+h*f;
   svg+='<path stroke="#375676" d="M65 '+z+'h'+w+'"/><text x="58" y="'+(z+4)+'" text-anchor="end">'+fmt((y1-(y1-y0)*f)/1000)+'</text><text x="'+(65+w*f)+'" y="301" text-anchor="middle">'+fmt((x0+(x1-x0)*f)/60)+'</text>';
 }
 for(const [key,color] of [['b','#ffd36a'],['a','#52ebdc']]){
   const line=q['l'+key];
   if(line.length)svg+='<polyline stroke="'+color+'" stroke-width="2" stroke-dasharray="'+(key==='a'?'none':'7 5')+'" points="'+line.map(([x,y])=>X(x)+','+Y(y)).join(' ')+'"/>';
   for(const [x,y] of q[key]){
     const title='<title>'+fmt(x)+' s · '+fmt(y)+' km</title>';
     svg+=key==='a'?'<circle cx="'+X(x)+'" cy="'+Y(y)+'" r="3.5" stroke="#081e38" fill="'+color+'">'+title+'</circle>':'<rect x="'+(X(x)-5)+'" y="'+(Y(y)-5)+'" width="10" height="10" stroke="'+color+'" stroke-width="2" fill="none">'+title+'</rect>';
   }
 }
 chart.innerHTML=svg;
}
pick.onchange=plot;
new ResizeObserver(plot).observe(chart);
TABLE_HERE
function switchNight(day){
 night=catalog[day];
 for(const b of tabs.children)b.setAttribute('aria-selected',String(b.dataset.day===day));
 for(const m of document.querySelectorAll('.movie[data-day]')){
   const section=m.closest('section');
   if(section && section.querySelector('h2')?.textContent.includes('SWAN'))section.hidden=m.dataset.day!==day;
 }
 by('fitDate').textContent=day+'. September 2025 · X09 · '+night.start+' UTC'+(night.tracks.length?'':' · Keine messbare Spur');
 by('fitData').hidden=!night.tracks.length;
 rows.splice(0,rows.length,...night.tracks.map(t=>t.row));
 pick.replaceChildren(...night.tracks.map(q=>new Option(q.row[0],q.row[0])));
 draw();plot();
}
for(const day of Object.keys(catalog)){
 const b=button(day+'.09.',()=>switchNight(day));b.dataset.day=day;b.setAttribute('role','tab');tabs.append(b);
}
switchNight('18');
})();