/* @ds-bundle: {"format":4,"namespace":"LabLattice","components":[{"name":"ColorPicker"},{"name":"CodeBlock"}]} */
(function(){

const WX=0.96422,WY=1,WZ=0.82521;
function lin2s(c){c=c<=0.0031308?12.92*c:1.055*Math.pow(c,1/2.4)-0.055;return c}
function s2lin(c){return c<=0.04045?c/12.92:Math.pow((c+0.055)/1.055,2.4)}
function lab2lin(L,a,b){const fy=(L+16)/116,fx=fy+a/500,fz=fy-b/200;const e=216/24389,k=24389/27;
 const f=t=>t*t*t>e?t*t*t:(116*t-16)/k;
 const X=WX*f(fx),Y=(L>k*e)?Math.pow(fy,3):L/k,Z=WZ*f(fz);
 return [3.1338561*X-1.6168667*Y-0.4906146*Z,-0.9787684*X+1.9161415*Y+0.0334540*Z,0.0719453*X-0.2289914*Y+1.4052427*Z]}
function lin2lab(r,g,bb){const X=(0.4360747*r+0.3850649*g+0.1430804*bb)/WX,Y=0.2225045*r+0.7168786*g+0.0606169*bb,Z=(0.0139322*r+0.0971045*g+0.7141733*bb)/WZ;
 const e=216/24389,k=24389/27;const f=t=>t>e?Math.cbrt(t):(k*t+16)/116;const fx=f(X),fy=f(Y),fz=f(Z);
 return [116*fy-16,500*(fx-fy),200*(fy-fz)]}
function rgb2lab(r,g,b){return lin2lab(s2lin(r/255),s2lin(g/255),s2lin(b/255))}
function lab2rgb(L,a,b){const l=lab2lin(L,a,b);return l.map(c=>Math.round(255*Math.min(1,Math.max(0,lin2s(Math.min(1,Math.max(0,c)))))))}
const EPS=0.0005;
function inGamut(L,a,b){const l=lab2lin(L,a,b);return l.every(c=>c>=-EPS&&c<=1+EPS)}
function cmax(L,h){let lo=0,hi=200;for(let i=0;i<40;i++){const m=(lo+hi)/2;inGamut(L,m*Math.cos(h),m*Math.sin(h))?lo=m:hi=m}return lo}
function rgb2hsv(r,g,b){r/=255;g/=255;b/=255;const mx=Math.max(r,g,b),mn=Math.min(r,g,b),d=mx-mn;let h=0;
 if(d){if(mx===r)h=((g-b)/d+6)%6;else if(mx===g)h=(b-r)/d+2;else h=(r-g)/d+4;h*=60}
 return [h,mx?d/mx:0,mx]}
function hsv2rgb(h,s,v){h=((h%360)+360)%360/60;const c=v*s,x=c*(1-Math.abs(h%2-1)),m=v-c;let r,g,b;
 if(h<1)[r,g,b]=[c,x,0];else if(h<2)[r,g,b]=[x,c,0];else if(h<3)[r,g,b]=[0,c,x];else if(h<4)[r,g,b]=[0,x,c];else if(h<5)[r,g,b]=[x,0,c];else[r,g,b]=[c,0,x];
 return [r+m,g+m,b+m].map(t=>Math.round(t*255))}
const STEP=12.8;
const LAT=[],BYL={};
for(let l=0;l<=100;l+=5){BYL[l]=[];for(let i=-10;i<=10;i++)for(let j=-10;j<=10;j++){const a=+(i*STEP).toFixed(1),b=+(j*STEP).toFixed(1);if(inGamut(l,a,b)){const p=[l,a,b];LAT.push(p);BYL[l].push(p)}}}
function lattice(Lab,ramp){ // all in-gamut lattice points; ramp=true limits L to 5,15..95
 const [L,a,b]=Lab,C=Math.hypot(a,b),h=Math.atan2(b,a);
 const Ls=[];for(let l=ramp?5:0;l<=(ramp?95:100);l+=ramp?10:5)Ls.push(l);
 const m0=cmax(L,h),s=m0>1e-6?Math.min(1,C/m0):0;
 const scale=Ls.map(l=>{const tc=s*cmax(l,h),ta=tc*Math.cos(h),tb=tc*Math.sin(h);let best=null,bd=1e9;
  for(const p of BYL[l]){const d=(p[1]-ta)**2+(p[2]-tb)**2;if(d<bd){bd=d;best=p}}
  return {L:l,a:best[1],b:best[2]}});
 let snap=null,sd=1e9;for(const p of LAT){if(ramp&&p[0]%10!==5)continue;const d=(p[0]-L)**2+(p[1]-a)**2+(p[2]-b)**2;if(d<sd){sd=d;snap=p}}
 const k=scale.findIndex(x=>x.L===snap[0]);scale[k]={L:snap[0],a:snap[1],b:snap[2]};
 return {h:h*180/Math.PI,s,C,scale,snap:scale[k]}}


const MARKUP="<div class=\"grid\">\n <div class=\"box\"><h2>HSV</h2>\n  <div class=\"hsvwrap\" id=\"hw\"><canvas id=\"hc\"></canvas><div class=\"mk\" id=\"mkH\"></div><div class=\"mk\" id=\"mkSV\"></div></div>\n  <div class=\"hov\"><i id=\"hovSw\" style=\"background:transparent\"></i><span id=\"hovTx\">hover the ring or square</span></div>\n  <div id=\"hsv\"></div></div>\n <div class=\"box\"><h2>RGB</h2><div id=\"rgb\"></div>\n  <div class=\"sl\" style=\"grid-template-columns:22px 1fr\"><label>#</label><input class=\"t\" id=\"hex\" maxlength=\"7\" spellcheck=\"false\" aria-label=\"Hex color\"></div>\n  <p class=\"note\">Hover a bar to see the color you would get by jumping to that value. Click or drag to set it.</p></div>\n <div class=\"box\"><h2>CIELAB</h2><div id=\"lab\"></div>\n  <p class=\"note\">Lab here is D50, as in CSS <code>lab()</code>. Striped parts of a bar are outside sRGB; setting one lands on the nearest in-gamut color.</p></div>\n</div>\n<div class=\"box out\"><h2>Result</h2>\n <div class=\"sw\">\n  <div><div class=\"cap\">Input</div><div class=\"big\" id=\"bigIn\"></div><div class=\"ro\" id=\"roIn\"></div></div>\n  <div><div class=\"cap\" id=\"snapCap\">Snapped to the lattice</div><div class=\"big\" id=\"bigSn\"></div><div class=\"ro\" id=\"roSn\"></div></div>\n </div>\n <div class=\"scale\" id=\"scale\" role=\"listbox\" aria-label=\"Lightness scale\"></div>\n <div class=\"row\"><label><input type=\"checkbox\" id=\"all\"> only the named-ramp steps (L 5, 15 \u2026 95)</label><button id=\"use\">Use selected as input</button><span id=\"info\"></span></div>\n <p class=\"note\" id=\"rule\"></p>\n</div>";
function mount(root){
root.innerHTML=MARKUP;root.classList.add('llp');const $=id=>root.querySelector('#'+id);
const clamp=(v,a,b)=>Math.min(b,Math.max(a,v));
const fmt=(v,d=1)=>String(+v.toFixed(d));
const hex=(r)=>'#'+r.map(x=>x.toString(16).padStart(2,'0')).join('').toUpperCase();
const css=(r)=>'rgb('+r.join(' ')+')';
let st={rgb:[66,64,191],h:241,lab:null,pick:null,ramp:false};
function sync(src){ // recompute derived from st.rgb
 const [h,s,v]=rgb2hsv(...st.rgb);
 st.s=s;st.v=v; if(s>0&&v>0)st.h=h;
 if(src!=='lab')st.lab=rgb2lab(...st.rgb);
}
function setRGB(r,src){st.rgb=r.map(x=>clamp(Math.round(x),0,255));st.pick=null;sync(src);render()}
function setHSV(h,s,v){st.h=((h%360)+360)%360;const r=hsv2rgb(st.h,s,v);st.rgb=r;st.pick=null;const [,s2,v2]=rgb2hsv(...r);st.s=s;st.v=v;st.lab=rgb2lab(...r);render()}
function setLab(L,a,b){const r=lab2rgb(L,a,b);st.rgb=r;st.pick=null;const [h,s,v]=rgb2hsv(...r);st.s=s;st.v=v;if(s>0&&v>0)st.h=h;st.lab=[L,a,b];render()}

/* ---------- sliders ---------- */
const defs=[];
function build(host,list){
 for(const d of list){
  const row=document.createElement('div');row.className='sl';
  row.innerHTML='<label>'+d.k+'</label><div class="strip" tabindex="0" role="slider" aria-label="'+d.name+'"><canvas></canvas><div class="thumb"></div><div class="ghost"><i></i><span></span></div></div><input class="n" type="number" step="'+d.step+'" min="'+d.min+'" max="'+d.max+'" aria-label="'+d.name+' value">';
  host.appendChild(row);
  d.strip=row.querySelector('.strip');d.cv=row.querySelector('canvas');d.th=row.querySelector('.thumb');d.gh=row.querySelector('.ghost');d.inp=row.querySelector('input');
  const valAt=e=>{const b=d.strip.getBoundingClientRect();const t=clamp((e.clientX-b.left)/b.width,0,1);return d.min+(d.max-d.min)*t};
  const snapv=v=>d.int?Math.round(v):+v.toFixed(1);
  let drag=false;
  d.strip.addEventListener('pointerdown',e=>{drag=true;d.strip.setPointerCapture(e.pointerId);d.set(snapv(valAt(e)))});
  d.strip.addEventListener('pointermove',e=>{const v=snapv(valAt(e));if(drag)d.set(v);
   const b=d.strip.getBoundingClientRect(),x=clamp(e.clientX-b.left,0,b.width);d.gh.style.left=clamp(x,50,b.width-50)+'px';
   const c=d.color(v);d.gh.firstChild.style.background=c?css(c):'transparent';d.gh.lastChild.textContent=fmt(v)+(c?'  '+hex(c):'  out of gamut')});
  d.strip.addEventListener('pointerup',()=>drag=false);d.strip.addEventListener('pointercancel',()=>drag=false);
  d.strip.addEventListener('keydown',e=>{const k={ArrowRight:1,ArrowUp:1,ArrowLeft:-1,ArrowDown:-1}[e.key];if(!k)return;e.preventDefault();d.set(clamp(d.get()+k*(e.shiftKey?10:1)*(d.int?1:0.5)*(d.step<1?0.2:1),d.min,d.max))});
  d.inp.addEventListener('change',()=>{const v=parseFloat(d.inp.value);if(!isNaN(v))d.set(clamp(v,d.min,d.max))});
  defs.push(d);
 }}
const rgbDef=(i,k,name)=>({k,name,min:0,max:255,step:1,int:true,get:()=>st.rgb[i],set:v=>{const r=st.rgb.slice();r[i]=v;setRGB(r)},color:v=>{const r=st.rgb.slice();r[i]=Math.round(v);return r}});
build($('rgb'),[rgbDef(0,'R','Red'),rgbDef(1,'G','Green'),rgbDef(2,'B','Blue')]);
const hsvRGB=(h,s,v)=>hsv2rgb(h,s,v);
build($('hsv'),[
 {k:'H',name:'Hue',min:0,max:360,step:1,int:false,get:()=>st.h,set:v=>setHSV(v,st.s,st.v),color:v=>hsvRGB(v,st.s,st.v)},
 {k:'S',name:'Saturation',min:0,max:100,step:1,int:false,get:()=>st.s*100,set:v=>setHSV(st.h,v/100,st.v),color:v=>hsvRGB(st.h,v/100,st.v)},
 {k:'V',name:'Value',min:0,max:100,step:1,int:false,get:()=>st.v*100,set:v=>setHSV(st.h,st.s,v/100),color:v=>hsvRGB(st.h,st.s,v/100)}]);
const labDef=(i,k,name,min,max)=>({k,name,min,max,step:0.1,int:false,get:()=>st.lab[i],set:v=>{const l=st.lab.slice();l[i]=v;setLab(...l)},color:v=>{const l=st.lab.slice();l[i]=v;return inGamut(...l)?lab2rgb(...l):null}});
build($('lab'),[labDef(0,'L','Lightness',0,100),labDef(1,'a','a (green to red)',-128,128),labDef(2,'b','b (blue to yellow)',-128,128)]);

function drawStrip(d){
 const cv=d.cv,w=Math.max(1,Math.round(cv.clientWidth)),h=cv.clientHeight||26,dpr=window.devicePixelRatio||1;
 cv.width=w*dpr;cv.height=h*dpr;const g=cv.getContext('2d');g.scale(dpr,dpr);
 const hatch=getComputedStyle(document.documentElement).getPropertyValue('--neutral-25')||'#333';
 for(let x=0;x<w;x+=2){const v=d.min+(d.max-d.min)*(x/(w-1||1));const c=d.color(v);
  if(c){g.fillStyle=css(c);g.fillRect(x,0,2,h)}else{g.fillStyle=((x>>2)&1)?'#3a3a3a':'#2a2a2a';g.fillRect(x,0,2,h)}}
}
function updSliders(){for(const d of defs){const v=d.get();d.th.style.left=((v-d.min)/(d.max-d.min)*100)+'%';
 d.strip.setAttribute('aria-valuenow',fmt(v));if(document.activeElement!==d.inp)d.inp.value=d.int?Math.round(v):fmt(v);drawStrip(d)}}

/* ---------- HSV ring + square ---------- */
const hc=$('hc'),hw=$('hw');const SZ=260;let dpr=window.devicePixelRatio||1;
hc.width=SZ*dpr;hc.height=SZ*dpr;const hg=hc.getContext('2d');
const R1=130,R0=106,SQ=Math.floor(R0*Math.SQRT2)-10,SX=SZ/2-SQ/2,SY=SZ/2-SQ/2;
function drawHSV(){
 const img=hg.createImageData(SZ*dpr,SZ*dpr),D=img.data;
 for(let py=0;py<SZ*dpr;py++)for(let px=0;px<SZ*dpr;px++){const x=px/dpr,y=py/dpr,i=(py*SZ*dpr+px)*4;
  const dx=x-SZ/2,dy=y-SZ/2,r=Math.hypot(dx,dy);let c=null;
  if(r<=R1&&r>=R0){c=hsv2rgb((Math.atan2(dy,dx)*180/Math.PI+360)%360,1,1);const edge=Math.min(R1-r,r-R0);if(edge<0.8){D[i+3]=Math.round(255*clamp(edge/0.8,0,1))}else D[i+3]=255}
  else if(x>=SX&&x<=SX+SQ&&y>=SY&&y<=SY+SQ){c=hsv2rgb(st.h,(x-SX)/SQ,1-(y-SY)/SQ);D[i+3]=255}
  if(c){D[i]=c[0];D[i+1]=c[1];D[i+2]=c[2]}}
 hg.putImageData(img,0,0)}
function placeMarkers(){
 const a=st.h*Math.PI/180,rm=(R0+R1)/2,sc=hc.clientWidth/SZ;
 const mh=$('mkH');mh.style.left=((SZ/2+rm*Math.cos(a))*sc)+'px';mh.style.top=((SZ/2+rm*Math.sin(a))*sc)+'px';mh.style.background=css(hsv2rgb(st.h,1,1));
 const ms=$('mkSV');ms.style.left=((SX+st.s*SQ)*sc)+'px';ms.style.top=((SY+(1-st.v)*SQ)*sc)+'px';ms.style.background=css(st.rgb)}
function hitHSV(e,mode){const b=hc.getBoundingClientRect(),k=SZ/b.width,x=(e.clientX-b.left)*k,y=(e.clientY-b.top)*k;
 const dx=x-SZ/2,dy=y-SZ/2,r=Math.hypot(dx,dy);
 if(mode==='ring'||(!mode&&r>=R0-2&&r<=R1+4&&!(x>=SX&&x<=SX+SQ&&y>=SY&&y<=SY+SQ)))return{mode:'ring',h:(Math.atan2(dy,dx)*180/Math.PI+360)%360};
 if(mode==='sq'||(!mode&&x>=SX-4&&x<=SX+SQ+4&&y>=SY-4&&y<=SY+SQ+4))return{mode:'sq',s:clamp((x-SX)/SQ,0,1),v:clamp(1-(y-SY)/SQ,0,1)};
 return null}
let hm=null;
hc.addEventListener('pointerdown',e=>{const t=hitHSV(e);if(!t)return;hm=t.mode;hc.setPointerCapture(e.pointerId);apply(hitHSV(e,hm))});
hc.addEventListener('pointermove',e=>{if(hm){apply(hitHSV(e,hm));return}const t=hitHSV(e);const sw=$('hovSw'),tx=$('hovTx');
 if(!t){sw.style.background='transparent';tx.textContent='hover the ring or square';return}
 const c=t.mode==='ring'?hsv2rgb(t.h,st.s,st.v):hsv2rgb(st.h,t.s,t.v);sw.style.background=css(c);
 tx.textContent=(t.mode==='ring'?'H '+Math.round(t.h)+'°':'S '+Math.round(t.s*100)+'  V '+Math.round(t.v*100))+'  '+hex(c)});
hc.addEventListener('pointerup',()=>hm=null);hc.addEventListener('pointercancel',()=>hm=null);
function apply(t){if(!t)return;if(t.mode==='ring')setHSV(t.h,st.s,st.v);else setHSV(st.h,t.s,t.v)}

/* ---------- output ---------- */
function ro(host,rows){host.innerHTML=rows.map(([k,v])=>'<span>'+k+'</span><input class="t" readonly value="'+v+'" onfocus="this.select()" aria-label="'+k+'">').join('')}
const hsvStr=r=>{const [h,s,v]=rgb2hsv(...r);return 'hsv('+fmt(h)+'° '+fmt(s*100)+'% '+fmt(v*100)+'%)'};
const labStr=l=>'lab('+fmt(l[0],2)+' '+fmt(l[1],2)+' '+fmt(l[2],2)+')';
const dE=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1],a[2]-b[2]);
let lastScale=null;
function renderOut(){
 const lab=rgb2lab(...st.rgb);const lt=lattice(lab,st.ramp);const sc=lt.scale;
 const best=lt.snap;
 const sel=(st.pick!=null&&sc.find(s=>s.L===st.pick))||best;st.sel=sel;
 $('bigIn').style.background=css(st.rgb);
 ro($('roIn'),[['HEX',hex(st.rgb)],['RGB',st.rgb.join(', ')],['HSV',hsvStr(st.rgb)],['Lab',labStr(lab)]]);
 const lv=[sel.L,sel.a,sel.b],r=lab2rgb(...lv);st.selRGB=r;
 $('bigSn').style.background=css(r);
 $('snapCap').textContent=(sel!==best?'Selected from the scale':'Snapped to the lattice');
 ro($('roSn'),[['HEX',hex(r)],['RGB',r.join(', ')],['HSV',hsvStr(r)],['Lab','lab('+sel.L+' '+sel.a+' '+sel.b+')']]);
 $('info').textContent='ΔE76 from input: '+fmt(dE(lab,lv),1);
 $('scale').innerHTML=sc.map(s=>{
  const r=lab2rgb(s.L,s.a,s.b),on=s.L===sel.L;
  return '<button class="step'+(on?' sel':'')+(s.L===best.L?' snap':'')+'" data-L="'+s.L+'" role="option" aria-selected="'+on+'" title="L '+s.L+'  a '+s.a+'  b '+s.b+'  '+hex(r)+'"><b style="background:'+css(r)+'"></b><small>'+s.L+'</small></button>'}).join('');
 $('rule').textContent='Snapping uses every lattice point that fits in sRGB: '+LAT.length+' of the 9,261 (L every 5, a and b every 12.8). The input snaps to the nearest one in Lab. The scale below holds this color’s Lab hue ('+fmt(lt.h<0?lt.h+360:lt.h,0)+'°) and its saturation ('+fmt(lt.s*100,0)+'% of the most chroma sRGB holds at its lightness) at each L and takes the nearest lattice point there, so the scale can reach neutral where the gamut runs out. The bold label is the snapped step. Named ramps in this system use only a subset of these points.'
}
$('scale').addEventListener('click',e=>{const b=e.target.closest('.step[data-L]');if(!b)return;st.pick=+b.dataset.L;renderOut()});
$('all').addEventListener('change',e=>{st.ramp=e.target.checked;st.pick=null;renderOut()});
$('use').addEventListener('click',()=>{if(st.selRGB)setRGB(st.selRGB)});
$('hex').addEventListener('change',e=>{let v=e.target.value.trim().replace(/^#/,'');if(/^[0-9a-f]{3}$/i.test(v))v=v.split('').map(c=>c+c).join('');
 if(/^[0-9a-f]{6}$/i.test(v))setRGB([0,2,4].map(i=>parseInt(v.slice(i,i+2),16)));else e.target.value=hex(st.rgb)});

function render(){updSliders();drawHSV();placeMarkers();renderOut();if(document.activeElement!==$('hex'))$('hex').value=hex(st.rgb)}
sync();render();
new ResizeObserver(()=>{updSliders();placeMarkers()}).observe(root);

}

/* ---------- code highlighting (Python) ---------- */
const PY_KEYWORD=new Set(['def','class','lambda','global','nonlocal','del']);
const PY_CONTROL=new Set(['for','in','if','elif','else','while','try','except','finally','with','return','yield','break','continue','pass','raise','import','from','as','and','or','not','is','assert','async','await']);
const PY_CONST=new Set(['True','False','None']);
const PY_TYPES=new Set(['int','float','str','bool','list','dict','set','tuple','frozenset','bytes','bytearray','object','type','range','complex','slice','memoryview','Exception','ValueError','TypeError','KeyError','IndexError','RuntimeError','AttributeError','StopIteration']);
const PY_FUNCS=new Set(['len','print','sorted','reversed','enumerate','zip','map','filter','sum','min','max','abs','isinstance','issubclass','open','input','any','all','round','repr','iter','next','getattr','setattr','hasattr','id','hash','format','divmod','pow','vars','dir','callable','super','staticmethod','classmethod','property']);
const escHtml=s=>s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
function lexPython(src){
 const re=/(#[^\n]*)|([rRbBuUfF]{0,2}(?:"""[\s\S]*?(?:"""|$)|\x27\x27\x27[\s\S]*?(?:\x27\x27\x27|$)|"(?:\\.|[^"\\\n])*"?|\x27(?:\\.|[^\x27\\\n])*\x27?))|(0[xX][0-9a-fA-F_]+|\d[\d_]*(?:\.\d[\d_]*)?(?:[eE][+-]?\d+)?)|([A-Za-z_]\w*)|([()\[\]{}])|(\s+)|([\s\S])/g;
 const out=[];let m,prev='',depth=0;
 while((m=re.exec(src))){
  const s=m[0];let ty='text';
  if(m[1])ty='comment';
  else if(m[2]){
   if(/^[rRbBuU]{0,1}[fF]|^[fF]/.test(s)&&/^[A-Za-z]*[fF]/.test(s.match(/^[A-Za-z]*/)[0]||'x')){
    for(const part of s.split(/(\{\{|\}\}|\{[^{}\n]*\})/)){
     if(!part)continue;
     if(part.length>2&&part[0]==='{'&&part!=='{{'){out.push(['constant','{']);out.push(['text',part.slice(1,-1)]);out.push(['constant','}'])}
     else out.push(['string',part])}
    prev=s;continue}
   ty='string'}
  else if(m[3])ty='constant';
  else if(m[4]){
   const w=s,next=src[re.lastIndex]||'';
   if(prev==='def')ty=/^__\w+__$/.test(w)?'magic':'function';
   else if(prev==='class')ty='type';
   else if(PY_KEYWORD.has(w))ty='keyword';
   else if(PY_CONTROL.has(w))ty='control';
   else if(PY_CONST.has(w))ty='constant';
   else if(prev==='.')ty=/^[A-Z][A-Z0-9_]*$/.test(w)?'constant':'text';
   else if(PY_TYPES.has(w))ty='type';
   else if(PY_FUNCS.has(w))ty='function';
   else if(/^[A-Z][A-Z0-9_]+$/.test(w))ty=next==='.'?'type':'constant';
   else if(/^[A-Z]/.test(w))ty='type';
  }
  else if(m[5]){
   if(')]}'.indexOf(s)>=0){depth=Math.max(0,depth-1);ty='b'+((depth%3)+1)}
   else{ty='b'+((depth%3)+1);depth++}}
  else if(m[6]){out.push(['ws',s]);continue}
  out.push([ty,s]);prev=s;
 }
 return out}
function highlight(code,lang){
 const toks=(lang==='plain')?[['text',String(code)]]:lexPython(String(code));
 const lines=[[]];
 for(const [ty,s] of toks){
  const parts=s.split('\n');
  parts.forEach((p,i)=>{if(i>0)lines.push([]);if(p)lines[lines.length-1].push((ty==='text'||ty==='ws')?escHtml(p):'<span class="tk tk-'+ty+'">'+escHtml(p)+'</span>')})}
 if(lines.length>1&&lines[lines.length-1].length===0)lines.pop();
 return lines.map(l=>'<span class="cl">'+l.join('')+'</span>').join('')}
const CodeBlock={
 render(code,opts){opts=opts||{};const start=opts.start||1;
  return '<pre class="code-block'+(opts.lineNumbers?' numbered':'')+'" style="counter-reset:ln '+(start-1)+'"><code>'+highlight(code,opts.lang||'python')+'</code></pre>'},
 mount(el,code,opts){el.innerHTML=CodeBlock.render(code,opts)}};

const color={rgb2lab,lab2rgb,hsv2rgb,rgb2hsv,inGamut,gamutMaxChroma:cmax,lattice,latticePoints:LAT};
window.LabLattice=Object.assign(window.LabLattice||{},{color:color,ColorPicker:{mount:mount},highlight:highlight,CodeBlock:CodeBlock});
})();
