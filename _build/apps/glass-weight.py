APP = dict(
slug="glass-weight", title="Glass Pane Weight", h1="Glass Pane Weight",
sub="Enter the pane size and the glass build-up: single, laminated or double glazed. Get the weight of each pane, kg per m², and how many people or suction cups it takes to lift it safely.",
meta=[("Sheet","T-58"),("Method","Mass = area × thickness × density"),("Units","mm, kg"),("By","@smart_tools_every_week")],
source="Soda-lime float glass density 2500 kg/m³ (EN 572-1), so 2.5 kg per m² for every mm of glass; PVB interlayer about 1070 kg/m³; the air or argon gap and the spacer are not counted (a few kg at most). Weight = width × height × total glass thickness × density. The lift limit per person and the suction cup working load are editable: use your own site rules and the cup maker's rated load. A guide for planning, not a lifting plan.",
inputs="""
      <div class="row">
        <label for="W">Pane width mm<input id="W" type="number" step="50" value="2400"></label>
        <label for="H">Pane height mm<input id="H" type="number" step="50" value="1500"></label>
      </div>
      <label for="PR">Build-up preset
        <select id="PR">
          <option value="6,0,0,0,12">Single 6 mm</option>
          <option value="10,0,0,0,12">Single 10 mm toughened</option>
          <option value="6,6,0,0.76,12">Laminated 6 + 6 (12.76)</option>
          <option value="6,6,0,0,12" selected>Double glazed 6 + 12 gap + 6</option>
          <option value="4,4,6,0.76,16">DGU, laminated 4.4.2 + 16 gap + 6</option>
          <option value="4,4,4,0,12">Triple 4 + 12 + 4 + 12 + 4</option>
        </select>
      </label>
      <div class="row">
        <label for="T1">Glass 1 mm<input id="T1" type="number" step="1" value="6"></label>
        <label for="T2">Glass 2 mm (0 = none)<input id="T2" type="number" step="1" value="6"></label>
      </div>
      <div class="row">
        <label for="T3">Glass 3 mm (0 = none)<input id="T3" type="number" step="1" value="0"></label>
        <label for="PV">PVB interlayer mm<input id="PV" type="number" step="0.38" value="0"></label>
      </div>
      <div class="row">
        <label for="G">Each gap mm (DGU)<input id="G" type="number" step="2" value="12"></label>
        <label for="N">Number of panes<input id="N" type="number" step="1" value="6"></label>
      </div>
      <div class="row">
        <label for="LP">Lift limit per person kg<input id="LP" type="number" step="1" value="25"></label>
        <label for="SC">Suction cup working load kg<input id="SC" type="number" step="5" value="40"></label>
      </div>
      <p class="note">The preset fills the glass fields; change any of them after. In a double or triple glazed unit only the glass is weighed: the gap holds air or argon and adds almost nothing. A laminated pane counts both plies plus the PVB. The lift limit is the share of the weight one person should carry: 25 kg is a common guide for a load held close to the body; a pane carried at arm's length or above the shoulder needs a lower figure.</p>
""",
right="""
      <div class="readout">
        <div><b>Pane weight</b><span id="oW" class="hi">–</span></div>
        <div><b>Per m²</b><span id="oK">–</span></div>
        <div><b>People to lift</b><span id="oP">–</span></div>
        <div><b>Suction cups</b><span id="oC">–</span></div>
      </div>
      <div class="views">
        <div class="view full"><h2>Pane and lifting crew <span id="elL"></span></h2><svg id="el" viewBox="0 0 600 380" role="img" aria-label="Elevation of the glass pane with the lifting crew"></svg></div>
        <div class="view"><h2>Build-up section <span id="seL"></span></h2><svg id="se" viewBox="0 0 420 260" role="img" aria-label="Section through the glass build-up"></svg></div>
        <div class="view"><h2>Where the weight is <span id="spL"></span></h2><svg id="sp" viewBox="0 0 420 260" role="img" aria-label="Bar of weight per layer"></svg></div>
      </div>
      <div class="data"><h2>Same pane in other glass <span id="dtL"></span></h2><div class="tablewrap"><table><thead><tr><th>Glass</th><th>kg/m²</th><th>One pane</th><th>People</th><th>Cups</th></tr></thead><tbody id="tb"></tbody></table></div></div>
      <div class="data"><h2>Order summary <span id="smL"></span></h2><div class="tablewrap"><table><thead><tr><th>Item</th><th>Value</th></tr></thead><tbody id="tb2"></tbody></table></div></div>
""",
css=".view.full svg{max-height:400px}",
js=r"""
const num=(id,min,max,def)=>{const v=parseFloat($(id).value);return Number.isFinite(v)?Math.min(max,Math.max(min,v)):def};
const RHO=2500,RPVB=1070;
$("PR").addEventListener("change",()=>{const v=$("PR").value.split(",").map(Number);["T1","T2","T3","PV","G"].forEach((k,i)=>$(k).value=v[i]);render()});
function calc(){
  const p={w:num("W",50,6000,2400),h:num("H",50,6000,1500),t1:num("T1",2,25,6),t2:num("T2",0,25,6),t3:num("T3",0,25,0),pv:num("PV",0,6,0),g:num("G",0,30,12),n:Math.round(num("N",1,999,6)),lp:num("LP",5,60,25),sc:num("SC",5,500,40)};
  p.area=p.w*p.h/1e6;
  p.panes=[p.t1,p.t2,p.t3].filter(t=>t>0);p.glass=p.panes.reduce((a,t)=>a+t,0);
  p.lam=p.pv>0&&p.panes.length>=2;const pv=p.lam?p.pv:0;
  p.kgG=p.area*p.glass/1000*RHO;p.kgP=p.area*pv/1000*RPVB;p.kg=p.kgG+p.kgP;p.kgm2=p.kg/p.area;
  p.gaps=Math.max(0,p.panes.length-1-(p.lam?1:0));p.unitT=p.glass+pv+p.gaps*p.g;
  p.people=Math.max(1,Math.ceil(p.kg/p.lp-1e-9));p.cups=Math.max(1,Math.ceil(p.kg/p.sc-1e-9));
  p.total=p.kg*p.n;p.guess2=2*p.lp;
  return p;
}
function person(sv,x,y,col){el("circle",{cx:x,cy:y,r:9,fill:col},sv);el("rect",{x:x-9,y:y+12,width:18,height:34,rx:6,fill:col},sv);el("rect",{x:x-8,y:y+48,width:7,height:26,fill:col},sv);el("rect",{x:x+1,y:y+48,width:7,height:26,fill:col},sv)}
function render(){
  const p=calc(),ink=css("--ink"),ink2=css("--ink-2"),red=css("--red"),blue=css("--blue"),ok=css("--ok");
  const M="IBM Plex Mono, monospace",GL="#5FB3D9";
  $("oW").textContent=fmt(p.kg,1)+" kg";$("oK").textContent=fmt(p.kgm2,1)+" kg/m²";
  $("oP").textContent=p.people+(p.people>1?" people":" person");$("oC").textContent=p.cups+(p.cups>1?" cups":" cup");
  // elevation
  const sv=$("el");sv.innerHTML="";const sc=Math.min(360/p.w,180/p.h),pw=p.w*sc,ph=p.h*sc,ox=(600-pw)/2,oy=64;
  el("rect",{x:ox,y:oy,width:pw,height:ph,fill:GL,"fill-opacity":.28,stroke:GL,"stroke-width":3},sv);
  el("line",{x1:ox+pw*.15,y1:oy+ph*.75,x2:ox+pw*.45,y2:oy+ph*.2,stroke:"#FFFFFF","stroke-opacity":.5,"stroke-width":3},sv);
  el("text",{x:300,y:oy-14,"text-anchor":"middle",fill:ink,"font-size":14,"font-family":M},sv,`${Math.round(p.w)} × ${Math.round(p.h)} mm · ${fmt(p.area,2)} m²`);
  el("text",{x:300,y:oy+ph/2+6,"text-anchor":"middle",fill:ink,"font-size":20,"font-weight":600,"font-family":M},sv,`${fmt(p.kg,1)} kg`);
  const nShow=Math.min(p.people,12),gap=Math.min(44,520/Math.max(nShow,1)),px0=300-(nShow-1)*gap/2,py=oy+ph+8;
  for(let i=0;i<nShow;i++)person(sv,px0+i*gap,Math.min(py,262),i<2?ok:red);
  const lab=p.people>12?`${p.people} people: use a vacuum lifter or crane`:`${p.people} × ${Math.round(p.lp)} kg each`;
  el("text",{x:300,y:376,"text-anchor":"middle",fill:p.people>2?red:ok,"font-size":14,"font-family":M},sv,lab);
  el("text",{x:16,y:24,fill:ink2,"font-size":13,"font-family":M},sv,`2 people carry ${Math.round(p.guess2)} kg`);
  el("text",{x:584,y:24,"text-anchor":"end",fill:ink2,"font-size":13,"font-family":M},sv,`${p.cups} cups @ ${Math.round(p.sc)} kg`);
  $("elL").textContent=p.people<=2?"two people can lift it":`${p.people-2} more than the usual two`;
  // section
  const s2=$("se");s2.innerHTML="";const tot=Math.max(p.unitT,1),k=Math.min(8,300/tot),bx=210-tot*k/2,top=40,hgt=170;let x=bx;
  const layers=[];p.panes.forEach((t,i)=>{layers.push(["glass",t]);if(i==0&&p.lam){layers.push(["pvb",p.pv])}else if(i<p.panes.length-1&&p.g>0)layers.push(["gap",p.g])});
  for(const [ty,t] of layers){const wdt=Math.max(t*k,ty=="pvb"?2:0);
    if(ty=="glass")el("rect",{x,y:top,width:wdt,height:hgt,fill:GL,"fill-opacity":.55,stroke:GL},s2);
    else if(ty=="pvb")el("rect",{x,y:top,width:wdt,height:hgt,fill:"#E8B84A",stroke:"#E8B84A"},s2);
    else {el("rect",{x,y:top,width:wdt,height:hgt,fill:"none",stroke:ink2,"stroke-dasharray":"3 4"},s2);el("rect",{x,y:top+hgt-14,width:wdt,height:14,fill:ink2,"fill-opacity":.5},s2)}
    x+=wdt}
  el("text",{x:210,y:26,"text-anchor":"middle",fill:ink,"font-size":13,"font-family":M},s2,`${fmt(p.unitT,2)} mm unit`);
  el("text",{x:210,y:234,"text-anchor":"middle",fill:ink2,"font-size":13,"font-family":M},s2,`glass ${fmt(p.glass,0)} mm${p.lam?` + PVB ${fmt(p.pv,2)}`:""}${p.gaps&&p.g?` · ${p.gaps} gap${p.gaps>1?"s":""} ${fmt(p.g,0)}`:""}`);
  el("text",{x:210,y:252,"text-anchor":"middle",fill:ink2,"font-size":12,"font-family":M},s2,`only the glass is weighed`);
  $("seL").textContent=p.gaps?(p.lam?"laminated insulating unit":"insulating unit"):(p.lam?"laminated":"monolithic");
  // weight bar
  const s3=$("sp");s3.innerHTML="";const bw=340,b0=40;let xx=b0;
  const parts=p.panes.map((t,i)=>[`glass ${i+1}`,p.area*t/1000*RHO,GL]);if(p.kgP>0)parts.push(["PVB",p.kgP,"#E8B84A"]);
  parts.forEach(([n,v,c],i)=>{const wv=v/p.kg*bw;el("rect",{x:xx,y:90,width:Math.max(wv,1),height:50,fill:c,"fill-opacity":.7,stroke:css("--sheet")},s3);
    el("text",{x:xx+wv/2,y:i%2?166:80,"text-anchor":"middle",fill:ink,"font-size":13,"font-family":M},s3,`${n} ${fmt(v,1)}`);xx+=wv});
  el("text",{x:b0,y:210,fill:ink2,"font-size":13,"font-family":M},s3,`2.5 kg per m² per mm of glass`);
  el("text",{x:b0,y:232,fill:ink2,"font-size":13,"font-family":M},s3,`${p.n} panes: ${fmt(p.total,0)} kg in all`);
  $("spL").textContent=`${fmt(p.kg,1)} kg`;
  // table
  const opts=[["4 mm",4,0],["5 mm",5,0],["6 mm",6,0],["8 mm",8,0],["10 mm",10,0],["12 mm",12,0],["Laminated 6.38",6,0.38],["Laminated 12.76",12,0.76],["DGU 6 + 6",12,0],["DGU 8 + 8",16,0],["Triple 4 + 4 + 4",12,0]];
  $("tb").innerHTML=opts.map(([n,t,pv])=>{const kg=p.area*(t*RHO+pv*RPVB)/1000;const pp=Math.max(1,Math.ceil(kg/p.lp-1e-9));return `<tr><td>${n}</td><td>${fmt(kg/p.area,1)}</td><td>${fmt(kg,1)} kg</td><td class="${pp>2?"bad":"ok"}">${pp}</td><td>${Math.max(1,Math.ceil(kg/p.sc-1e-9))}</td></tr>`}).join("");
  $("dtL").textContent=`${Math.round(p.w)} × ${Math.round(p.h)} mm`;
  const rows=[["Area each",fmt(p.area,2)+" m²"],["Weight each",fmt(p.kg,1)+" kg"],["Panes",p.n],["Total area",fmt(p.area*p.n,2)+" m²"],["Total weight",fmt(p.total,0)+" kg"],["Unit thickness",fmt(p.unitT,2)+" mm"]];
  $("tb2").innerHTML=rows.map(r=>`<tr><td>${r[0]}</td><td>${r[1]}</td></tr>`).join("");
  $("smL").textContent=`${fmt(p.total/1000,2)} t on the truck`;
}
""")
