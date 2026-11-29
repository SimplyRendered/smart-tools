rows = [("Side","2100","580","2"),("Top / base","1764","580","2"),("Shelf","870","560","4"),("Partition","2000","560","1"),("Part E","0","0","0"),("Part F","0","0","0")]
prow = "".join(f"""
      <div class="prow"><span class="key k{i}">{k}</span><input id="L{k}" type="number" step="1" value="{l}" aria-label="Part {k} {n} length mm"><input id="W{k}" type="number" step="1" value="{w}" aria-label="Part {k} {n} width mm"><input id="Q{k}" type="number" step="1" value="{q}" aria-label="Part {k} {n} quantity"></div>""" for i,(k,(n,l,w,q)) in enumerate(zip("ABCDEF",rows)))
APP = dict(
slug="plywood-cut", title="Plywood Cutting Layout", h1="Plywood Cutting Layout",
sub="Type the part sizes. It lays them out on 8 × 4 ft (or any) sheets with the saw kerf, shows how many sheets you really need and draws every cut piece.",
meta=[("Sheet","T-68"),("Method","Guillotine packing"),("Units","mm"),("By","@smart_tools_every_week")],
source="Geometry only. Parts are placed with straight edge-to-edge (guillotine) cuts, as on a panel saw, adding the saw kerf between neighbours. The tool tries many part orders and keeps the layout with the fewest sheets; it is a good layout, not a proof of the smallest possible. 'By area' is total part area ÷ sheet area, rounded up. Check actual sheet sizes, edge trim and grain direction with your supplier and carpenter.",
inputs="""
      <label for="SH">Sheet
        <select id="SH">
          <option value="2440,1220" selected>8 × 4 ft · 2440 × 1220</option>
          <option value="2135,1220">7 × 4 ft · 2135 × 1220</option>
          <option value="1830,1220">6 × 4 ft · 1830 × 1220</option>
          <option value="c">Custom</option>
        </select>
      </label>
      <div class="row">
        <label for="SL">Sheet length<input id="SL" type="number" step="5" value="2440"></label>
        <label for="SW">Sheet width<input id="SW" type="number" step="5" value="1220"></label>
      </div>
      <div class="row">
        <label for="KF">Saw kerf mm<input id="KF" type="number" step="0.5" value="3"></label>
        <label for="TR">Edge trim mm<input id="TR" type="number" step="1" value="0"></label>
      </div>
      <label for="GR">Grain
        <select id="GR"><option value="free" selected>Parts may be turned</option><option value="lock">Keep length along the grain</option></select>
      </label>
      <div class="parts"><div class="prow head"><span></span><span>Length</span><span>Width</span><span>Qty</span></div>""" + prow + """
      </div>
      <p class="note">A side, B top / base, C shelf, D partition, E and F spare. Set quantity 0 to skip a row. Up to 60 of each part.</p>
""",
right="""
      <div class="readout">
        <div><b>Sheets needed</b><span id="oS" class="hi">–</span></div>
        <div><b>By area only</b><span id="oA">–</span></div>
        <div><b>Sheet used</b><span id="oU">–</span></div>
        <div><b>Parts placed</b><span id="oP">–</span></div>
      </div>
      <div class="views">
        <div class="view full"><h2>Cutting layout <span id="vL"></span></h2><svg id="sv" viewBox="0 0 600 340" role="img" aria-label="Sheets with every part drawn in position"></svg></div>
      </div>
      <div class="data"><h2>Cut list <span id="dtL"></span></h2><div class="tablewrap"><table><thead><tr><th>Part</th><th>Size mm</th><th>Qty</th><th>Area m²</th><th>On sheets</th></tr></thead><tbody id="tb"></tbody></table></div></div>
      <div class="data" style="border-top:1.5px solid var(--ink)"><h2>Sheet by sheet <span>kerf counted</span></h2><div class="tablewrap"><table><thead><tr><th>Sheet</th><th>Parts</th><th>Used %</th><th>Left over m²</th></tr></thead><tbody id="t2"></tbody></table></div></div>
""",
css=""".prow{display:grid;grid-template-columns:22px 1fr 1fr .7fr;gap:6px;align-items:center;margin-bottom:6px}
.prow input{padding:7px 6px;min-width:0}.prow.head span{font:600 10px/1 var(--body);letter-spacing:.1em;text-transform:uppercase;color:var(--ink-2)}
.key{font:600 13px/22px var(--mono);text-align:center;color:#111;width:22px;height:22px}
.k0{background:#E8B567}.k1{background:#8CC7E8}.k2{background:#A9D88B}.k3{background:#E59BB4}.k4{background:#C3B0EA}.k5{background:#E7DD72}
.view.full svg{max-height:620px}""",
js=r"""
window.addEventListener("resize",()=>render());
const num=(id,min,max,def)=>{const v=parseFloat($(id).value);return Number.isFinite(v)?Math.min(max,Math.max(min,v)):def};
const COL=["#E8B567","#8CC7E8","#A9D88B","#E59BB4","#C3B0EA","#E7DD72"],KEYS="ABCDEF",NAMES=["Side","Top / base","Shelf","Partition","Part E","Part F"];
$("SH").addEventListener("input",()=>{const v=$("SH").value;if(v!=="c"){const [a,b]=v.split(",");$("SL").value=a;$("SW").value=b}render()});
function pack(items,SL,SW,kf,rot,fit,split){
  const sheets=[];
  for(const it of items){
    let best=null;
    const tryIn=(sh,si)=>{for(let fi=0;fi<sh.free.length;fi++){const f=sh.free[fi];
      for(const turned of (rot?[false,true]:[false])){const l=(turned?it.w:it.l)+kf,w=(turned?it.l:it.w)+kf;
        if(l<=f.l+1e-9&&w<=f.w+1e-9){const sc=fit===0?Math.min(f.l-l,f.w-w):fit===1?f.l*f.w-l*w:f.x*1e5+f.y;
          const key=si*1e12+sc;if(!best||key<best.key)best={key,sh,fi,l,w,turned}}}}};
    sheets.forEach(tryIn);
    if(!best){const sh={free:[{x:0,y:0,l:SL+kf,w:SW+kf}],parts:[]};tryIn(sh,sheets.length);if(!best)continue;sheets.push(sh)}
    const {sh,fi,l,w,turned}=best,f=sh.free.splice(fi,1)[0];
    sh.parts.push({x:f.x,y:f.y,l:l-kf,w:w-kf,k:it.k,turned});
    const rl=f.l-l,rw=f.w-w,alongL=split===0?rl<rw:split===1?rl>=rw:false;
    // alongL: the cut runs along the sheet length first
    const R=alongL?{x:f.x+l,y:f.y,l:rl,w:w}:{x:f.x+l,y:f.y,l:rl,w:f.w};
    const B=alongL?{x:f.x,y:f.y+w,l:f.l,w:rw}:{x:f.x,y:f.y+w,l:l,w:rw};
    if(R.l>kf&&R.w>kf)sh.free.push(R);if(B.l>kf&&B.w>kf)sh.free.push(B);
  }
  return sheets;
}
function solve(items,SL,SW,kf,rot){
  let seed=7;const rnd=()=>(seed=(seed*16807)%2147483647)/2147483647;
  const orders=[(a,b)=>b.l*b.w-a.l*a.w,(a,b)=>Math.max(b.l,b.w)-Math.max(a.l,a.w)||b.l*b.w-a.l*a.w,(a,b)=>b.l-a.l||b.w-a.w,(a,b)=>b.w-a.w||b.l-a.l,(a,b)=>(b.l+b.w)-(a.l+a.w)];
  let best=null,bs=Infinity;
  const consider=list=>{for(let fit=0;fit<3;fit++)for(let sp=0;sp<3;sp++){const s=pack(list,SL,SW,kf,rot,fit,sp);
    const last=s.length?s[s.length-1].parts.reduce((a,p)=>a+p.l*p.w,0)/(SL*SW):0;const sc=s.length+last*0.5;if(sc<bs){bs=sc;best=s}}};
  for(const o of orders)consider([...items].sort(o));
  const base=[...items].sort(orders[1]),n=items.length>80?15:60;
  for(let t=0;t<n&&base.length>1;t++){const l=[...base];for(let i=0;i<1+t%5;i++){const a=Math.floor(rnd()*l.length),b=Math.floor(rnd()*l.length);[l[a],l[b]]=[l[b],l[a]]}consider(l)}
  return best||[];
}
function calc(){
  const SL=num("SL",300,6000,2440),SW=num("SW",300,3000,1220),kf=num("KF",0,12,3),tr=num("TR",0,50,0),rot=$("GR").value!=="lock";
  const uL=SL-2*tr,uW=SW-2*tr,types=[],items=[],big=[];
  [...KEYS].forEach((K,k)=>{const l=Math.round(num("L"+K,0,6000,0)),w=Math.round(num("W"+K,0,6000,0)),q=Math.round(num("Q"+K,0,60,0));
    if(l<20||w<20||q<1)return;const fits=(l<=uL&&w<=uW)||(rot&&w<=uL&&l<=uW);types.push({k,l,w,q,fits});
    if(!fits){big.push(K);return}for(let i=0;i<q;i++)items.push({k,l,w})});
  const sheets=solve(items,uL,uW,kf,rot);
  const area=items.reduce((s,i)=>s+i.l*i.w,0),byArea=Math.ceil(area/(SL*SW)-1e-9),n=sheets.length;
  return {SL,SW,kf,tr,rot,types,items,big,sheets,area,byArea,n,used:n?area/(n*SL*SW)*100:0};
}
function render(){
  const r=calc(),ink=css("--ink"),ink2=css("--ink-2"),M="IBM Plex Mono, monospace";
  const placed=r.sheets.reduce((s,h)=>s+h.parts.length,0),want=r.types.reduce((s,t)=>s+t.q,0);
  $("oS").textContent=r.n;$("oA").textContent=r.byArea;$("oU").textContent=Math.round(r.used)+" %";
  $("oP").textContent=placed+" / "+want;$("oP").className=placed<want?"bad":"";
  const s=$("sv");s.innerHTML="";
  const one=window.innerWidth<500,show=Math.min(r.n,12),cols=one?1:2,vw=one?340:600,cw=one?330:290,k=Math.min(cw/r.SL,200/r.SW),rowH=r.SW*k+30,rowsN=Math.max(1,Math.ceil(show/cols));
  const H=rowsN*rowH+6;s.setAttribute("viewBox",`0 0 ${vw} ${H}`);
  for(let i=0;i<show;i++){const ox=5+(i%cols)*300,oy=Math.floor(i/cols)*rowH+22,sh=r.sheets[i];
    el("text",{x:ox,y:oy-6,fill:ink,"font-size":14,"font-family":M},s,`Sheet ${i+1} · ${Math.round(sh.parts.reduce((a,p)=>a+p.l*p.w,0)/(r.SL*r.SW)*100)} %`);
    el("rect",{x:ox,y:oy,width:r.SL*k,height:r.SW*k,fill:"#6B7580","fill-opacity":.28,stroke:ink,"stroke-width":1.5},s);
    for(const p of sh.parts){const x=ox+(r.tr+p.x)*k,y=oy+(r.tr+p.y)*k,w=p.l*k,h=p.w*k;
      el("rect",{x,y,width:Math.max(.5,w),height:Math.max(.5,h),fill:COL[p.k],stroke:"#222","stroke-width":.8},s);
      if(w>16&&h>14)el("text",{x:x+w/2,y:y+h/2+(h>34&&w>66?-3:5),"text-anchor":"middle",fill:"#111","font-size":14,"font-weight":600,"font-family":M},s,KEYS[p.k]);
      if(h>34&&w>66)el("text",{x:x+w/2,y:y+h/2+13,"text-anchor":"middle",fill:"#111","font-size":11,"font-family":M},s,`${Math.round(p.turned?p.w:p.l)}×${Math.round(p.turned?p.l:p.w)}`)}}
  if(!r.n)el("text",{x:vw/2,y:30,"text-anchor":"middle",fill:ink2,"font-size":14,"font-family":M},s,"Enter a part with length, width and quantity");
  $("vL").textContent=r.n>show?`first ${show} of ${r.n} sheets`:`grey = left over`;
  $("tb").innerHTML=r.types.map(t=>{const on=r.sheets.map((h,i)=>h.parts.some(p=>p.k===t.k)?i+1:0).filter(Boolean);
    return `<tr><td>${KEYS[t.k]} · ${NAMES[t.k]}</td><td>${t.l} × ${t.w}</td><td>${t.q}</td><td>${fmt(t.l*t.w*t.q/1e6,2)}</td><td class="${t.fits?'':'bad'}">${t.fits?on.join(", "):"too big"}</td></tr>`}).join("")||'<tr><td colspan="5">No parts yet</td></tr>';
  $("dtL").textContent=r.big.length?`${r.big.join(", ")} will not fit on the sheet`:`${fmt(r.area/1e6,2)} m² of parts`;
  $("t2").innerHTML=r.sheets.map((h,i)=>{const a=h.parts.reduce((s,p)=>s+p.l*p.w,0);return `<tr><td>${i+1}</td><td>${h.parts.map(p=>KEYS[p.k]).sort().join(" ")}</td><td>${Math.round(a/(r.SL*r.SW)*100)}</td><td>${fmt((r.SL*r.SW-a)/1e6,2)}</td></tr>`}).join("")||'<tr><td colspan="4">–</td></tr>';
}
""")
