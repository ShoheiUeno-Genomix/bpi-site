# 病院ページの地図のデータとスクリプト（js/hospmap.js）を作る
import json,re,os
from shapely.geometry import shape
import hosp_sets
SRC='/home/claude/map/'
def build(slug):
    D=hosp_sets.get(slug); HOSPITALS,POS=D.HOSPITALS,D.POS
    town=json.load(open(SRC+f'town-{slug}.json')); g=json.load(open(SRC+f's-{slug}.json'))
    geo=shape(g['features'][0]['geometry']).simplify(.00018)
    polys=list(geo.geoms) if geo.geom_type=='MultiPolygon' else [geo]
    ring=[[[round(y,5),round(x,5)] for x,y in p.exterior.coords] for p in polys if p.area>1e-6]
    tw={}
    for t in town:
        if t.get('koaza'): continue
        m=re.match(r'(.+?)([一二三四五六七八九十]+丁目)?$',t['town']); tw.setdefault(m[1],[]).append([m[2] or '',round(t['lat'],4),round(t['lng'],4)])
    H=[dict(i=h['navi'],n=h['name'],s=POS[h['navi']][2],p=[POS[h['navi']][0],POS[h['navi']][1]],d=POS[h['navi']][3]) for h in HOSPITALS]
    J=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':'))
    os.makedirs('js',exist_ok=True)
    open('js/'+D.MAPJS,'w').write(f'(function(){{var H={J(H)},T={J(tw)},B={J(ring)};\n'+JS+'})();')
    return tw
JS=r'''
var $=function(s){return document.querySelector(s)},el=$('#hmap');
if(!el||!window.L)return;
var map=L.map(el,{scrollWheelZoom:false,zoomSnap:.25,attributionControl:true,minZoom:10,maxZoom:18});
if(window.ResizeObserver) new ResizeObserver(function(){map.invalidateSize({animate:false})}).observe(el);
map.attributionControl.setPrefix(false);
L.tileLayer('https://cyberjapandata.gsi.go.jp/xyz/pale/{z}/{x}/{y}.png',{maxZoom:18,attribution:'<a href="https://maps.gsi.go.jp/development/ichiran.html" target="_blank" rel="noopener">国土地理院</a>'}).addTo(map);
var area=L.polygon(B,{color:'#1F4A3A',weight:2.5,fillColor:'#8FA596',fillOpacity:.12,interactive:false}).addTo(map);
var bb=area.getBounds();H.forEach(function(h){bb.extend(h.p)});
function fit(){map.fitBounds(bb,{padding:[6,6],animate:false})}
fit();
var gurl=function(h){var c=document.getElementById('h'+h.i);return c?c.querySelector('.go').href:'#'};
var M={};
H.forEach(function(h){
  var ic=L.divIcon({className:'hpin hpin-'+h.d,html:'<i></i><b>'+h.s+'</b>',iconSize:[0,0]});
  var m=L.marker(h.p,{icon:ic,title:h.n,alt:h.n,keyboard:true}).addTo(map);
  m.bindPopup(function(){return '<b class="pn">'+h.n+'</b>'+(h.m?'<span class="pm">'+place+'から車で約'+h.m+'分（目安）</span>':'')+'<a class="pa" href="#h'+h.i+'">この病院の詳しい情報へ</a><a class="pb" href="'+gurl(h)+'" target="_blank" rel="noopener">Googleマップで道順を見る ↗</a>'},{offset:[0,-6],maxWidth:240,autoPanPadding:[16,16]});
  M[h.i]=m});
el.addEventListener('click',function(e){var a=e.target.closest('.pa');if(a){e.preventDefault();jump(a.getAttribute('href').slice(1))}});
function jump(id){var c=document.getElementById(id);if(!c)return;if(c.hidden&&window.hospReset)window.hospReset();c.scrollIntoView({behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth',block:'start'});c.classList.add('hit');setTimeout(function(){c.classList.remove('hit')},2200);c.focus({preventScroll:true})}
document.querySelectorAll('.hm-list a').forEach(function(a){a.addEventListener('click',function(e){e.preventDefault();jump(a.getAttribute('href').slice(1))})});
var place='',home,s1=$('#hm-town'),s2=$('#hm-cho'),msg=$('#hm-msg'),ol=$('.hm-list'),orig=[].slice.call(ol.children);
Object.keys(T).forEach(function(k){s1.add(new Option(k,k))});
function dist(a,b){var r=Math.PI/180,x=(b[1]-a[1])*r*Math.cos((a[0]+b[0])/2*r),y=(b[0]-a[0])*r;return Math.sqrt(x*x+y*y)*6371}
function show(p,name){place=name;map.closePopup();
  if(home)map.removeLayer(home);
  home=L.marker(p,{icon:L.divIcon({className:'hhome',html:'<b>'+(name==='現在地'?'現在地':'自宅付近')+'</b><i></i>',iconSize:[0,0]}),zIndexOffset:500,interactive:false}).addTo(map);
  H.forEach(function(h){h.k=dist(p,h.p)*1.35;h.m=Math.max(2,Math.round(h.k/18*60))});
  map.fitBounds(L.latLngBounds(bb.getSouthWest(),bb.getNorthEast()).extend(p),{padding:[6,6]});
  var by={};H.forEach(function(h){by[h.i]=h});
  orig.slice().sort(function(a,b){return by[a.dataset.i].k-by[b.dataset.i].k}).forEach(function(l){ol.appendChild(l);l.querySelector('.mn').textContent='車で約'+by[l.dataset.i].m+'分'});
  document.querySelectorAll('.hcard').forEach(function(c){var h=by[c.id.slice(1)],t=c.querySelector('.tm');t.hidden=false;t.textContent=name+'から車で約'+h.m+'分（目安）'});
  msg.textContent=name+'から近い順に並べました。時間は、直線距離から計算した目安です。渋滞や信号は含みません。'}
function cho(){var a=T[s1.value]||[];s2.innerHTML='';if(a.length>1){s2.add(new Option('丁目を選ぶ',''));a.forEach(function(x,i){s2.add(new Option(x[0]||s1.value,i))});s2.disabled=false}else{s2.add(new Option('丁目なし',0));s2.disabled=true;if(a.length)show([a[0][1],a[0][2]],s1.value+a[0][0])}}
s1.addEventListener('change',cho);
s2.addEventListener('change',function(){if(s2.value==='')return;var x=T[s1.value][s2.value];show([x[1],x[2]],s1.value+x[0])});
var g=$('#hm-geo');if(!navigator.geolocation)g.hidden=true;
g.addEventListener('click',function(){msg.textContent='現在地を確認しています…';navigator.geolocation.getCurrentPosition(function(p){s1.value='';cho();show([p.coords.latitude,p.coords.longitude],'現在地')},function(){msg.textContent='現在地を取得できませんでした。町名から選んでください。'},{timeout:10000,maximumAge:60000})});
$('.hm-pick').hidden=false;
var w=el.clientWidth;window.addEventListener('resize',function(){if(el.clientWidth!==w){w=el.clientWidth;map.invalidateSize();fit()}});
'''
