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
  const night={"12": {"alpha": 84.27, "angle": 65.8, "wind": 372.0, "lag": 55.4, "hour": "12.09. 23", "tracks": [{"id": "12V1", "pts": [[1, 5, 0.283857, 0.696015, 887], [11, 15, 0.293351, 0.687604, 922], [16, 20, 0.298099, 0.683398, 940], [21, 25, 0.308115, 0.672282, 979], [26, 30, 0.310963, 0.669759, 989], [36, 40, 0.313812, 0.667235, 1000], [41, 45, 0.312862, 0.668076, 996], [46, 50, 0.311392, 0.671623, 989], [51, 55, 0.316139, 0.667417, 1007], [56, 60, 0.315097, 0.672827, 1000], [61, 65, 0.318466, 0.667599, 1014], [66, 70, 0.318038, 0.665735, 1014], [71, 75, 0.323306, 0.658824, 1035], [76, 80, 0.32986, 0.657506, 1056]], "v": 29.2, "raw": 17.4, "err": 2.8, "rad": 29.3, "matches": 9}, {"id": "12K-2", "pts": [[11, 15, 0.326247, 0.651732, 1049], [16, 20, 0.327197, 0.650891, 1053], [21, 25, 0.330045, 0.648367, 1063], [26, 30, 0.332894, 0.645844, 1074], [31, 35, 0.345422, 0.625771, 1127], [41, 45, 0.348178, 0.627817, 1134], [51, 55, 0.346279, 0.629499, 1127], [56, 60, 0.358286, 0.612132, 1176], [61, 65, 0.349313, 0.617838, 1145], [71, 75, 0.364933, 0.606244, 1201], [76, 80, 0.365361, 0.608108, 1201], [81, 85, 0.369252, 0.600175, 1219], [86, 90, 0.369252, 0.600175, 1219]], "v": 42.2, "raw": 37.0, "err": 3.2, "rad": 42.4, "matches": 8}, {"id": "12K+3", "pts": [[1, 5, 0.268572, 0.714042, 827], [6, 10, 0.271421, 0.711518, 838], [11, 15, 0.274269, 0.708995, 848], [16, 20, 0.282815, 0.701425, 880], [21, 25, 0.291881, 0.69115, 915], [26, 30, 0.279966, 0.703948, 869], [31, 35, 0.289982, 0.692832, 908], [41, 45, 0.295158, 0.690491, 926], [46, 50, 0.296107, 0.68965, 929], [51, 55, 0.305174, 0.679374, 965], [56, 60, 0.308358, 0.683284, 972], [66, 70, 0.30698, 0.682261, 968]], "v": 34.6, "raw": 39.9, "err": 3.4, "rad": 34.8, "matches": 8}, {"id": "12K-4", "pts": [[41, 45, 0.581171, 0.403469, 2013], [46, 50, 0.58359, 0.399082, 2023], [51, 55, 0.583069, 0.401787, 2020], [56, 60, 0.587817, 0.397581, 2038], [61, 65, 0.597312, 0.38917, 2073], [66, 70, 0.600589, 0.388511, 2083], [71, 75, 0.595841, 0.392717, 2066], [76, 80, 0.597647, 0.395603, 2069]], "v": 35.9, "raw": 41.7, "err": 8.1, "rad": 36.1, "matches": 6}, {"id": "12K+5", "pts": [[51, 55, 0.545148, 0.455572, 1865], [56, 60, 0.555072, 0.449025, 1900], [61, 65, 0.568885, 0.434544, 1953], [66, 70, 0.570263, 0.435567, 1956]], "v": 119.6, "raw": 75.8, "err": 25.2, "rad": 120.2, "matches": 4}, {"id": "12K-6", "pts": [[16, 20, 0.15724, 0.801449, 421], [21, 25, 0.160089, 0.798926, 432], [31, 35, 0.161559, 0.79538, 439], [36, 40, 0.173474, 0.782581, 485]], "v": 48.8, "raw": 51.4, "err": 19.2, "rad": 49.1, "matches": 3}]}, "18": {"alpha": 99.98, "angle": 49.0, "wind": 501.0, "lag": 39.4, "hour": "18.09. 23", "tracks": [{"id": "18K+1", "pts": [[26, 30, 0.27402, 0.705482, 849], [36, 40, 0.28647, 0.694649, 896], [41, 45, 0.292764, 0.686868, 920], [51, 55, 0.303299, 0.677702, 960], [56, 60, 0.309455, 0.67465, 981], [61, 65, 0.315611, 0.671598, 1002], [66, 70, 0.323821, 0.662151, 1034], [71, 75, 0.328609, 0.657984, 1052], [76, 80, 0.335313, 0.652151, 1077], [81, 85, 0.341059, 0.647151, 1098], [86, 90, 0.345848, 0.642985, 1116], [91, 95, 0.35351, 0.636318, 1144], [96, 100, 0.357888, 0.630204, 1162], [101, 104, 0.362677, 0.626037, 1180]], "v": 54.0, "raw": 53.2, "err": 0.5, "rad": 54.8, "matches": 13}, {"id": "18V2", "pts": [[46, 50, 0.225176, 0.747981, 668], [51, 55, 0.228598, 0.7427, 683], [56, 60, 0.231471, 0.7402, 693], [61, 65, 0.243921, 0.729367, 739], [66, 70, 0.249667, 0.724367, 761], [71, 75, 0.251173, 0.720753, 768], [76, 80, 0.251721, 0.717971, 771], [81, 85, 0.257057, 0.711024, 793], [86, 90, 0.263761, 0.705191, 817], [91, 95, 0.267183, 0.699909, 832], [96, 100, 0.274844, 0.693243, 860], [101, 104, 0.27635, 0.689629, 867]], "v": 44.5, "raw": 37.3, "err": 2.0, "rad": 45.2, "matches": 10}, {"id": "18K-3", "pts": [[26, 30, 0.313291, 0.655182, 1006], [31, 35, 0.312333, 0.656015, 1002], [36, 40, 0.322868, 0.646849, 1041], [41, 45, 0.329572, 0.641016, 1066], [46, 50, 0.327657, 0.642682, 1059], [51, 55, 0.338191, 0.633516, 1098], [56, 60, 0.34257, 0.627401, 1116], [61, 65, 0.350232, 0.620735, 1144], [66, 70, 0.358442, 0.611287, 1176], [71, 75, 0.36323, 0.607121, 1194], [76, 80, 0.368019, 0.602954, 1212]], "v": 53.1, "raw": 54.7, "err": 2.5, "rad": 53.9, "matches": 7}, {"id": "18K+4", "pts": [[66, 70, 0.696098, 0.331318, 2419], [71, 75, 0.698424, 0.331599, 2426], [81, 85, 0.723191, 0.298528, 2526], [86, 90, 0.725787, 0.305486, 2529], [91, 95, 0.729895, 0.292694, 2551], [96, 100, 0.749326, 0.26657, 2629], [101, 104, 0.753157, 0.263237, 2643]], "v": 81.5, "raw": 71.4, "err": 7.5, "rad": 82.7, "matches": 6}, {"id": "18K+5", "pts": [[71, 75, 0.556411, 0.448252, 1904], [76, 80, 0.578843, 0.447169, 1975], [81, 85, 0.594986, 0.437731, 2032], [91, 95, 0.608532, 0.421336, 2086], [96, 100, 0.630421, 0.406899, 2164], [101, 104, 0.643829, 0.395233, 2213]], "v": 118.4, "raw": 98.3, "err": 8.5, "rad": 120.2, "matches": 4}, {"id": "18K+6", "pts": [[76, 80, 0.504966, 0.499927, 1709], [81, 85, 0.505514, 0.497146, 1713], [86, 90, 0.516049, 0.487979, 1752], [91, 95, 0.520428, 0.481865, 1769], [96, 100, 0.532878, 0.471032, 1816], [101, 104, 0.536709, 0.467699, 1830]], "v": 65.2, "raw": 58.7, "err": 6.3, "rad": 66.2, "matches": 4}, {"id": "18K+7", "pts": [[41, 45, 0.535198, 0.487448, 1812], [46, 50, 0.543408, 0.478001, 1844], [51, 55, 0.549702, 0.47022, 1869], [56, 60, 0.565845, 0.460783, 1926], [61, 65, 0.573645, 0.449387, 1958]], "v": 90.2, "raw": 95.3, "err": 6.8, "rad": 91.6, "matches": 4}, {"id": "18K-8", "pts": [[41, 45, 0.557784, 0.433231, 1919], [46, 50, 0.564488, 0.427398, 1943], [51, 55, 0.576938, 0.416565, 1990], [56, 60, 0.593629, 0.404347, 2050], [61, 65, 0.601429, 0.392951, 2082]], "v": 104.8, "raw": 128.9, "err": 8.0, "rad": 106.4, "matches": 3}, {"id": "18K-9", "pts": [[71, 75, 0.587473, 0.407399, 2029], [76, 80, 0.605669, 0.391566, 2096], [81, 85, 0.621402, 0.380181, 2153], [91, 95, 0.632214, 0.361556, 2199], [96, 100, 0.65041, 0.345724, 2267]], "v": 105.1, "raw": 111.7, "err": 11.6, "rad": 106.7, "matches": 3}, {"id": "18K-10", "pts": [[86, 90, 0.478975, 0.51102, 1620], [91, 95, 0.482396, 0.505739, 1634], [96, 100, 0.49731, 0.490458, 1691], [101, 104, 0.499225, 0.488792, 1698]], "v": 72.8, "raw": 82.7, "err": 15.9, "rad": 74.0, "matches": 4}, {"id": "18K+11", "pts": [[81, 85, 0.43957, 0.549915, 1471], [86, 90, 0.441076, 0.5463, 1478], [91, 95, 0.448328, 0.537686, 1507], [101, 104, 0.459273, 0.530467, 1546]], "v": 48.5, "raw": 51.5, "err": 5.6, "rad": 49.3, "matches": 3}, {"id": "18K-12", "pts": [[46, 50, 0.508935, 0.491865, 1727], [51, 55, 0.516049, 0.487979, 1752], [56, 60, 0.528228, 0.47047, 1801], [61, 65, 0.538215, 0.464084, 1837]], "v": 91.9, "raw": 98.8, "err": 7.8, "rad": 93.3, "matches": 3}, {"id": "18K-13", "pts": [[66, 70, 0.733593, 0.277955, 2572], [71, 75, 0.732225, 0.276841, 2569], [81, 85, 0.75521, 0.256841, 2654], [86, 90, 0.756168, 0.256008, 2657]], "v": 61.7, "raw": 66.9, "err": 14.7, "rad": 62.6, "matches": 3}, {"id": "18K-14", "pts": [[76, 80, 0.534112, 0.460741, 1826], [86, 90, 0.55258, 0.451585, 1890], [91, 95, 0.556411, 0.448252, 1904], [96, 100, 0.556959, 0.44547, 1908]], "v": 51.2, "raw": 44.8, "err": 11.8, "rad": 52.0, "matches": 3}, {"id": "18V15", "pts": [[71, 75, 0.331482, 0.655484, 1063], [76, 80, 0.345029, 0.639089, 1116], [81, 85, 0.350365, 0.632141, 1137], [91, 95, 0.380879, 0.594069, 1258]], "v": 115.7, "raw": 136.4, "err": 12.4, "rad": 117.5, "matches": 3}]}, "20": {"alpha": 104.59, "angle": 44.0, "wind": 342.0, "lag": 55.8, "hour": "20.09. 23", "tracks": [{"id": "20K+1", "pts": [[71, 75, 0.513037, 0.469942, 1752], [81, 85, 0.531543, 0.454209, 1821], [86, 90, 0.543601, 0.446457, 1864], [91, 95, 0.551763, 0.442017, 1893], [101, 105, 0.586224, 0.415219, 2019], [106, 110, 0.595595, 0.404753, 2055]], "v": 98.6, "raw": 80.8, "err": 5.3, "rad": 101.9, "matches": 4}, {"id": "20K-2", "pts": [[66, 70, 0.549886, 0.41113, 1904], [71, 75, 0.554756, 0.40699, 1922], [76, 80, 0.568393, 0.395397, 1972], [81, 85, 0.573263, 0.391257, 1990], [86, 90, 0.578133, 0.387116, 2008], [91, 95, 0.58653, 0.377479, 2041]], "v": 62.3, "raw": 63.6, "err": 4.8, "rad": 64.3, "matches": 4}, {"id": "20K-3", "pts": [[81, 85, 0.219007, 0.727403, 659], [86, 90, 0.229722, 0.718294, 699], [91, 95, 0.234592, 0.714154, 717], [101, 105, 0.256021, 0.695936, 796]], "v": 72.8, "raw": 86.6, "err": 5.3, "rad": 75.2, "matches": 3}]}, "21": {"alpha": 106.72, "angle": 41.7, "wind": 310.0, "lag": 60.4, "hour": "21.09. 23", "tracks": [{"id": "21V1", "pts": [[66, 70, 0.441574, 0.588669, 1451], [76, 80, 0.455855, 0.575881, 1504], [86, 90, 0.461567, 0.570766, 1525], [91, 95, 0.463365, 0.573754, 1529], [96, 100, 0.464423, 0.568209, 1536], [101, 105, 0.474367, 0.561604, 1572], [106, 110, 0.479972, 0.561182, 1589], [111, 115, 0.481031, 0.555636, 1596], [116, 120, 0.485262, 0.554146, 1611], [121, 125, 0.489493, 0.552657, 1625]], "v": 33.2, "raw": 29.8, "err": 1.9, "rad": 34.6, "matches": 6}, {"id": "21K-2", "pts": [[21, 25, 0.190557, 0.778959, 540], [26, 30, 0.192884, 0.779174, 547], [31, 35, 0.189076, 0.782584, 533], [36, 40, 0.2005, 0.772354, 575], [41, 45, 0.199019, 0.775979, 568], [46, 50, 0.201453, 0.771502, 579], [51, 55, 0.200923, 0.774274, 575], [61, 65, 0.212348, 0.764044, 618], [66, 70, 0.214252, 0.762339, 625]], "v": 21.4, "raw": 23.2, "err": 3.0, "rad": 22.3, "matches": 6}, {"id": "21K+3", "pts": [[46, 50, 0.240589, 0.752547, 713], [51, 55, 0.242071, 0.748922, 721], [56, 60, 0.242071, 0.748922, 721], [61, 65, 0.251062, 0.74317, 752], [66, 70, 0.258678, 0.73635, 781], [76, 80, 0.265343, 0.730382, 806], [86, 90, 0.266295, 0.72953, 809]], "v": 30.7, "raw": 19.4, "err": 4.1, "rad": 32.1, "matches": 7}, {"id": "21K-4", "pts": [[46, 50, 0.403812, 0.60869, 1320], [51, 55, 0.410477, 0.602723, 1345], [56, 60, 0.422217, 0.599106, 1384], [61, 65, 0.430256, 0.594206, 1412], [71, 75, 0.459134, 0.575244, 1515]], "v": 85.5, "raw": 91.6, "err": 7.0, "rad": 89.3, "matches": 3}, {"id": "21K-5", "pts": [[81, 85, 0.640971, 0.433108, 2178], [86, 90, 0.656311, 0.414775, 2238], [91, 95, 0.657156, 0.418615, 2238], [96, 100, 0.662339, 0.416273, 2256], [106, 110, 0.684766, 0.393893, 2341]], "v": 64.2, "raw": 65.9, "err": 10.6, "rad": 67.1, "matches": 3}, {"id": "21K-6", "pts": [[96, 100, 0.597813, 0.464857, 2022], [101, 105, 0.605959, 0.455265, 2054], [106, 110, 0.61971, 0.44525, 2103], [116, 120, 0.63452, 0.42969, 2160], [121, 125, 0.633991, 0.432462, 2157]], "v": 62.9, "raw": 38.7, "err": 9.0, "rad": 65.7, "matches": 3}, {"id": "21K-7", "pts": [[71, 75, 0.664986, 0.40241, 2274], [76, 80, 0.656733, 0.416695, 2238], [81, 85, 0.640971, 0.433108, 2178], [91, 95, 0.601621, 0.461447, 2036]], "v": -133.6, "raw": -120.9, "err": 12.1, "rad": -139.5, "matches": 3}]}, "28": {"alpha": 117.47, "angle": 28.5, "wind": 408.0, "lag": 37.5, "hour": "28.09. 23", "tracks": []}}[tag],pick=get('.formpick');
  const enabled=shapes||document.createElement('input');
  if(!shapes){enabled.type='checkbox';enabled.checked=true;const lab=document.createElement('label');lab.append(enabled,' Formen markieren');pick.parentElement.before(lab)}
  for(const f of night.tracks)pick.add(new Option(f.id,f.id));
  const shown=()=>night.tracks.filter(f=>pick.value==='Alle'||f.id===pick.value);
  const color=f=>f.id.includes('V')?'#ffaacc':f.id.includes('+')?'#68ffef':'#ffc37d';
  function paths(){
    graph.querySelectorAll('.fp').forEach(x=>x.remove());
    if(!enabled.checked)return;
    for(const f of shown())for(const [a,b,x,y,d] of f.pts){
     const dot=document.createElement('span');
     dot.className='fp';dot.title=f.id+' · Bilder '+a+'–'+b+' · '+d+' px';
     dot.style.cssText='position:absolute;width:7px;height:7px;transform:translate(-50%,-50%);border-radius:50%;box-shadow:0 0 0 1px #041425;background:'+color(f)+';left:'+100*(d-lo)/(hi-lo)+'%;top:'+100*((a+b-1)/2-first)/(end-first)+'%';
     graph.append(dot);
    }
  }
  pick.onchange=async()=>{
    if(loading)return;
    pause();focused=false;target=null;geometry();
    enabled.checked=true;lens.checked=pick.value!=='Alle';
    if(!rows.length)await read();
    if(rows.length===total)await show(lens.checked?shown()[0].pts[0][0]-1:i)
  };
  function updateForms(){
   paths();magnify();
  }
  const widths={"12V1": 46, "12K-2": 50, "12K+3": 43, "12K-4": 45, "12K+5": 39, "12K-6": 43, "18K+1": 35, "18V2": 39, "18K-3": 38, "18K+4": 50, "18K+5": 50, "18K+6": 35, "18K+7": 48, "18K-8": 43, "18K-9": 52, "18K-10": 31, "18K+11": 35, "18K-12": 41, "18K-13": 45, "18K-14": 44, "18V15": 35, "20K+1": 36, "20K-2": 31, "20K-3": 51, "21V1": 45, "21K-2": 42, "21K+3": 41, "21K-4": 52, "21K-5": 58, "21K-6": 41, "21K-7": 58},models={"swan12": [7.077, -1.374, -7.164, -1.983, -1.967], "clear12": [36.819, -6.458, -35.514, -9.306, -11.91], "swan18": [-4.998, 1.072, -23.665, -7.079, -0.36], "clear18": [-26.561, 6.031, -117.559, -33.627, -4.521], "swan20": [-2.664, 0.173, -14.756, -5.143, -1.247], "clear20": [-14.57, 1.6, -73.158, -19.072, -10.816], "swan21": [-1.255, 0.328, -16.181, -6.92, -0.531], "clear21": [-6.316, 2.047, -79.339, -31.575, -4.82], "swan28": [-14.205, 0.918, -37.66, -15.205, 2.273], "clear28": [-68.999, 4.274, -184.12, -84.953, 9.402]};
  const flat=get('.sky'),surface=document.createElement('canvas'),ctx=surface.getContext('2d',{willReadFrequently:true});
  surface.className='skyview';inner.append(surface);
  function paintSky(img){
    surface.hidden=!flat.checked;
    if(!flat.checked)return;
    const w=img.naturalWidth,h=img.naturalHeight;
    surface.width=w;surface.height=h;ctx.drawImage(img,0,0);
    const pixels=ctx.getImageData(0,0,w,h),a=pixels.data,[A,B,C,D,E]=models[key+tag];
    for(let j=0,k=0;j<h;j++){
     const y=j/h-.5;
     for(let l=0;l<w;l++,k+=4){
      const x=l/w-.5;
      const v=a[k]-Math.max(-60,Math.min(60,A*x+B*y+C*x*x+D*y*y+E*x*y));
      a[k]=a[k+1]=a[k+2]=v;
     }
    }
    ctx.putImageData(pixels,0,0);
  }
  flat.onchange=()=>{if(rows.length)show(i);else photo.decode().then(()=>paintSky(photo))};
  const crop=document.createElement('div');crop.style.overflow='hidden';stage.prepend(crop);crop.append(inner);
  function magnify(){
    const z=lens.checked?4:1;
    const q=target!==null?(target-100)/3348:(tag==='21'?.04:.45);
    let [x,y]=tag==='18'?[270/960,326/472]:axis[0].map((v,n)=>v+q*(axis[1][n]-v));
    if(pick.value!=='Alle'){
      const ps=shown()[0].pts;
      x=ps.reduce((a,p)=>a+p[2],0)/ps.length;y=ps.reduce((a,p)=>a+p[3],0)/ps.length;
    }
    const offset=v=>Math.min(0,Math.max(1-z,.5-z*v));
    const dx=offset(x),dy=offset(y);
    inner.style.transform='translate('+100*dx+'%,'+100*dy+'%) scale('+z+')';
    stage.querySelectorAll('.feature').forEach(x=>x.remove());
    const all=shown(),f=all[0];
    get('.formstat').textContent=all.length===1?f.id+' · '+f.v+' km/s projiziert · '+f.rad+' km/s bei radialer Bewegung':all.length+' Prüfspuren · OMNI an der Erde '+night.wind+' km/s';
    stage.style.marginBlock='';
    paths();
    if(!enabled.checked||!rows.length)return;
    let above=0,below=0;
    for(const f of all)for(const [a,b,px,py] of f.pts){
      const X=dx+z*px,Y=dy+z*py;
      if(X<0||X>1||Y<0||Y>1)continue;
      const gap=Math.max(15,widths[f.id]*1.3*z*stage.clientWidth/960);
      above=Math.max(above,gap+40-Y*stage.clientHeight);
      below=Math.max(below,gap+17-(1-Y)*stage.clientHeight);
    }
    stage.style.marginBlock=above+'px '+below+'px';
    for(const f of all)for(const [a,b,px,py] of f.pts){
      if(a>i+1||b<i+1)continue;
      const X=dx+z*px,Y=dy+z*py;
      if(X<0||X>1||Y<0||Y>1)continue;
      const gap=Math.max(15,widths[f.id]*1.3*z*stage.clientWidth/960);
      above=Math.max(above,gap+40-Y*stage.clientHeight);
      below=Math.max(below,gap+17-(1-Y)*stage.clientHeight);
      stage.style.marginBlock=above+'px '+below+'px';
      for(const sign of [-1,1]){
        const line=document.createElement('span');
        line.className='feature';
        line.style.cssText='position:absolute;width:2px;height:13px;pointer-events:none;background:'+color(f)+';left:'+100*X+'%;top:calc('+100*Y+'% + '+(sign*gap-(sign<0?13:0))+'px)';
        if(sign<0){
          const note=document.createElement('b');note.textContent=f.id;
          note.style.cssText='position:absolute;bottom:100%;left:50%;transform:translateX(-50%);white-space:nowrap;color:'+color(f)+';background:#051726e6;font-size:12px;padding:1px 3px';
          line.append(note);
        }
        stage.append(line);
      }
    }
  }
  enabled.onchange=updateForms;
  const resizer=new ResizeObserver(()=>magnify());
  resizer.observe(inner);
  lens.onchange=magnify;
  if(shapes){
   shapes.onchange=magnify;
   get('.bend').onclick=async()=>{
    if(loading)return;
    pick.value="Alle";pause();focused=false;target=null;geometry();
    if(key!=='clear'){clean.checked=true;await change()}
    if(rows.length!==total)return;
    shapes.checked=lens.checked=true;mark.checked=false;await show(55);
   };
  }
  const track=get('.movie-seek'), play=get('.play'), mark=get('.mark'), rate=get('.fps');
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
   drawHits();paths();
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
   const speed=Number(rate.value);
   if(busy)timer=setTimeout(()=>show(i+1),1000/([1,2,5,10,15].includes(speed)?speed:1));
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
   photo.src=img.src;paintSky(img);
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
  geometry();magnify();line.hidden=true;
  rate.onchange=schedule;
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

