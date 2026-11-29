APP = dict(
slug="wardrobe-layout", title="Wardrobe Layout Planner", h1="Wardrobe Layout Planner",
sub="Enter the wardrobe size and how many long-hang, double-hang, shelf and drawer bays you want. It checks that long coats and short shirts really fit, and counts rail length and garments, on a live elevation and section.",
meta=[("Sheet","T-61"),("Method","Clear heights per bay"),("Units","mm"),("By","@smart_tools_every_week")],
source="Clear height C = overall height − plinth − loft − 2 panels. Long hang needs C − rod drop ≥ long-hanging space; double hang needs half of that ≥ short-hanging space. Defaults: short hanging 940 and long hanging 1880 (Houzz walk-in wardrobe guide; The Little Design Corner gives about 950 and 1900), internal depth for hangers at least about 510 mm (Asian Paints, 20 in), shelf and drawer depth 450. Rod drop, shelf gap, hanger width, rod span and garment spacing are typical working values, not code limits: edit them to suit your carpenter and your client.",
inputs="""
      <div class="row">
        <label for="W">Width mm<input id="W" type="number" step="50" value="2400"></label>
        <label for="H">Height mm<input id="H" type="number" step="50" value="2400"></label>
      </div>
      <div class="row">
        <label for="D">Depth mm (with doors)<input id="D" type="number" step="10" value="600"></label>
        <label for="PL">Plinth mm<input id="PL" type="number" step="10" value="100"></label>
      </div>
      <div class="row">
        <label for="LF">Loft box mm (0 = none)<input id="LF" type="number" step="10" value="450"></label>
        <label for="T">Panel thickness<input id="T" type="number" step="1" value="18"></label>
      </div>
      <div class="row">
        <label for="NL">Long-hang bays<input id="NL" type="number" step="1" value="1"></label>
        <label for="ND">Double-hang bays<input id="ND" type="number" step="1" value="1"></label>
      </div>
      <div class="row">
        <label for="NS">Shelf bays<input id="NS" type="number" step="1" value="0"></label>
        <label for="NR">Drawer bays<input id="NR" type="number" step="1" value="1"></label>
      </div>
      <div class="row">
        <label for="LN">Long hang needs mm<input id="LN" type="number" step="10" value="1880"></label>
        <label for="SN">Short hang needs mm<input id="SN" type="number" step="10" value="940"></label>
      </div>
      <div class="row">
        <label for="DC">Drawers per bay<input id="DC" type="number" step="1" value="3"></label>
        <label for="DH">Drawer front mm<input id="DH" type="number" step="10" value="250"></label>
      </div>
      <div class="row">
        <label for="RD">Rod drop mm<input id="RD" type="number" step="5" value="50"></label>
        <label for="SG">Shelf gap mm<input id="SG" type="number" step="10" value="300"></label>
      </div>
      <div class="row">
        <label for="MD">Min hanger depth<input id="MD" type="number" step="10" value="510"></label>
        <label for="MS">Max rod span<input id="MS" type="number" step="50" value="1000"></label>
      </div>
      <div class="row">
        <label for="HW">Min bay width<input id="HW" type="number" step="10" value="450"></label>
        <label for="GS">Garment pitch mm<input id="GS" type="number" step="5" value="50"></label>
      </div>
      <p class="note">Bays share the width equally. Loft box sits above the doors. Long hang is dresses, coats and sarees; short hang is shirts, trousers and kurtas. Rod drop is the rod centre below the shelf above it.</p>
""",
right="""
      <div class="readout">
        <div><b>Bay width</b><span id="oB" class="hi">–</span></div>
        <div><b>Hanging rail</b><span id="oR">–</span></div>
        <div><b>Hang space</b><span id="oG">–</span></div>
        <div><b>Checks failing</b><span id="oF">–</span></div>
      </div>
      <div class="views">
        <div class="view full"><h2>Front elevation <span id="elL"></span></h2><svg id="ev" viewBox="0 0 600 400" role="img" aria-label="Wardrobe front elevation with every bay"></svg></div>
        <div class="view full"><h2>Section through the first bay <span id="seL"></span></h2><svg id="se" viewBox="0 0 600 300" role="img" aria-label="Side section of the first bay"></svg></div>
      </div>
      <div class="data"><h2>Bay by bay <span id="dtL"></span></h2><div class="tablewrap"><table><thead><tr><th>Bay</th><th>Type</th><th>Clear width</th><th>Space</th><th>Needs</th><th>Garments</th><th>Result</th></tr></thead><tbody id="tb"></tbody></table></div></div>
""",
css=".view.full svg{max-height:430px}",
js=r"""
const num=(id,min,max,def)=>{const v=parseFloat($(id).value);return Number.isFinite(v)?Math.min(max,Math.max(min,v)):def};
const int=(id,min,max,def)=>Math.round(num(id,min,max,def));
const TN={L:"Long hang",D:"Double hang",S:"Shelves",R:"Drawers"};
function calc(){
  const p={W:num("W",300,8000,2400),H:num("H",900,4000,2400),D:num("D",200,1200,600),pl:num("PL",0,300,100),t:num("T",6,40,18),
    loft:num("LF",0,1200,450),nL:int("NL",0,8,1),nD:int("ND",0,8,1),nS:int("NS",0,8,0),nR:int("NR",0,8,1),
    ln:num("LN",600,2600,1880),sn:num("SN",300,1600,940),dc:int("DC",1,8,3),dh:num("DH",100,400,250),
    rd:num("RD",0,300,50),sg:num("SG",100,600,300),md:num("MD",200,800,510),ms:num("MS",300,3000,1000),hw:num("HW",100,1000,450),gs:num("GS",10,200,50)};
  if(p.nL+p.nD+p.nS+p.nR<1)p.nL=1;
  p.n=p.nL+p.nD+p.nS+p.nR;
  p.bw=Math.max(1,(p.W-(p.n+1)*p.t)/p.n);
  p.C=Math.max(0,p.H-p.pl-p.loft-2*p.t);
  p.di=p.D-25;
  const types=[];["L","D","S","R"].forEach((k,i)=>{for(let j=0;j<[p.nL,p.nD,p.nS,p.nR][i];j++)types.push(k)});
  p.bays=types.map(k=>{
    const b={k,w:p.bw,ok:true,msgs:[],rail:0,items:0,shelves:0,space:0,need:0};
    if(k==="L"){b.space=p.C-p.rd;b.need=p.ln;b.rail=p.bw;b.ok=b.space>=b.need;}
    else if(k==="D"){b.space=(p.C-p.rd)/2;b.need=p.sn;b.rail=2*p.bw;b.ok=b.space>=b.need;}
    else if(k==="S"){b.shelves=Math.max(0,Math.floor((p.C-p.sg)/(p.sg+p.t)));b.space=p.sg;b.need=p.sg;b.ok=b.shelves>=1;}
    else{b.bank=p.dc*p.dh;const rem=p.C-b.bank-p.t;b.shelves=Math.max(0,Math.floor((rem-p.sg)/(p.sg+p.t)));b.space=rem;b.need=p.sg;b.ok=rem>=p.sg;}
    if(k==="L"||k==="D"){b.items=Math.floor(b.rail/p.gs);
      if(b.w>p.ms){b.ok=false;b.msgs.push("span")}
      if(b.w<p.hw){b.ok=false;b.msgs.push("narrow")}}
    return b});
  p.rail=p.bays.reduce((s,b)=>s+b.rail,0);
  p.items=p.bays.reduce((s,b)=>s+b.items,0);
  p.depthOK=p.di>=p.md;
  p.fails=p.bays.filter(b=>!b.ok).length+(p.depthOK?0:1);
  return p;
}
function render(){
  const p=calc(),ink=css("--ink"),ink2=css("--ink-2"),rule=css("--rule"),M="IBM Plex Mono, monospace";
  const GOOD="#2F8A57",BAD="#E5483A";
  $("oB").textContent=Math.round(p.bw)+" mm";
  $("oR").textContent=(p.rail/1000).toFixed(1)+" m";
  const fh=p.bays.find(b=>b.k==="L"||b.k==="D");$("oG").textContent=fh?Math.round(fh.space)+" mm":"–";$("oG").className=fh&&fh.ok?"ok":"bad";
  $("oF").textContent=p.fails;$("oF").className=p.fails?"bad":"ok";
  // elevation
  const sv=$("ev");sv.innerHTML="";
  const k=Math.min(360/p.W,320/p.H),dw=p.W*k,dh=p.H*k,ox=(600-dw)/2,oy=24,base=oy+dh,tk=Math.max(1.2,p.t*k);
  sv.setAttribute("viewBox","0 0 600 "+Math.ceil(base+54));
  el("line",{x1:ox-20,y1:base+1,x2:ox+dw+20,y2:base+1,stroke:ink2,"stroke-width":2},sv);
  el("rect",{x:ox,y:oy,width:dw,height:dh,fill:"none",stroke:ink,"stroke-width":2},sv);
  const topC=oy+(p.loft>0?p.loft*k+tk:tk);          // top of clear zone
  const botC=base-p.pl*k-tk;                        // bottom of clear zone
  if(p.loft>0){el("line",{x1:ox,y1:oy+p.loft*k,x2:ox+dw,y2:oy+p.loft*k,stroke:ink,"stroke-width":Math.max(1.5,tk)},sv);
    el("text",{x:ox+dw/2,y:oy+p.loft*k/2+5,"text-anchor":"middle",fill:ink2,"font-size":13,"font-family":M},sv,"loft "+Math.round(p.loft));}
  el("rect",{x:ox,y:base-p.pl*k,width:dw,height:p.pl*k,fill:ink2,"fill-opacity":.35,stroke:ink,"stroke-width":1},sv);
  let x=ox+tk;const bwk=p.bw*k;
  p.bays.forEach((b,i)=>{
    const x0=x,x1=x+bwk;
    if(i>0)el("rect",{x:x0-tk,y:oy,width:tk,height:dh-p.pl*k,fill:ink,"fill-opacity":.8},sv);
    if(b.k==="L"||b.k==="D"){
      const rods=b.k==="L"?[topC+p.rd*k]:[topC+p.rd*k,topC+p.rd*k+(p.C-p.rd)/2*k];
      rods.forEach((ry,j)=>{
        const hang=b.k==="L"?p.ln:p.sn,gy=ry+Math.min(hang,b.k==="L"?p.C-p.rd:(p.C-p.rd)/2)*k;
        const gcol=b.ok?"#6FB0F0":BAD;
        for(let gx=x0+3;gx<x1-2;gx+=Math.max(4,p.gs*k*1.6)){el("rect",{x:gx,y:ry,width:Math.max(2,p.gs*k*.8),height:Math.max(1,gy-ry),fill:gcol,"fill-opacity":.45},sv);}
        el("line",{x1:x0,y1:ry,x2:x1,y2:ry,stroke:ink,"stroke-width":2.5},sv);
      });
      if(b.k==="D")el("line",{x1:x0,y1:topC+p.rd*k+(p.C-p.rd)/2*k-3,x2:x1,y2:topC+p.rd*k+(p.C-p.rd)/2*k-3,stroke:rule,"stroke-width":.8,"stroke-dasharray":"3 3"},sv);
    } else {
      let yy=botC;
      if(b.k==="R"){for(let d=0;d<p.dc;d++){const hh=p.dh*k;yy-=hh;
        if(yy<topC)break;
        el("rect",{x:x0+1,y:yy+1,width:bwk-2,height:hh-2,fill:"none",stroke:ink,"stroke-width":1.2},sv);
        el("line",{x1:x0+bwk/2-8,y1:yy+hh/2,x2:x0+bwk/2+8,y2:yy+hh/2,stroke:ink,"stroke-width":2},sv);}
        yy-=tk;if(yy>topC)el("rect",{x:x0,y:yy,width:bwk,height:tk,fill:ink,"fill-opacity":.8},sv);}
      for(let s=0;s<b.shelves;s++){yy-=p.sg*k+tk;if(yy<topC)break;el("rect",{x:x0,y:yy,width:bwk,height:tk,fill:ink,"fill-opacity":.8},sv);}
    }
    el("text",{x:(x0+x1)/2,y:base+18,"text-anchor":"middle",fill:b.ok?GOOD:BAD,"font-size":13,"font-family":M},sv,b.k==="L"?"Long":b.k==="D"?"Double":b.k==="S"?"Shelf":"Drawer");
    x=x1+tk;
  });
  el("text",{x:300,y:base+42,"text-anchor":"middle",fill:ink,"font-size":13,"font-family":M},sv,`${Math.round(p.W)} × ${Math.round(p.H)} mm · clear height ${Math.round(p.C)} mm`);
  // labels at sides
  const fl=p.bays.find(b=>b.k==="L"||b.k==="D");
  if(fl){const ok=fl.ok;el("text",{x:ox+dw+12,y:topC+30,fill:ok?GOOD:BAD,"font-size":13,"font-family":M},sv,fl.k==="L"?"long hang":"short hang");
    el("text",{x:ox+dw+12,y:topC+48,fill:ok?GOOD:BAD,"font-size":13,"font-family":M},sv,`${Math.round(fl.space)} ${ok?"≥":"<"} ${Math.round(fl.need)}`);}
  $("elL").textContent=p.fails?"red = fails a check":"all bays pass";
  // section through first bay
  const s2=$("se");s2.innerHTML="";
  const ks=Math.min(300/p.D,240/p.H),sx=(600-p.D*ks)/2,sw=p.D*ks,sh=p.H*ks,sy=18,sb=sy+sh;
  s2.setAttribute("viewBox","0 0 600 "+Math.ceil(sb+40));
  el("line",{x1:sx-30,y1:sb+1,x2:sx+sw+30,y2:sb+1,stroke:ink2,"stroke-width":2},s2);
  const tks=Math.max(1.2,p.t*ks);
  el("rect",{x:sx,y:sy,width:sw,height:sh,fill:"none",stroke:ink,"stroke-width":1.5},s2);
  el("rect",{x:sx,y:sb-p.pl*ks,width:sw,height:p.pl*ks,fill:ink2,"fill-opacity":.35},s2);
  el("line",{x1:sx+sw-1,y1:sy,x2:sx+sw-1,y2:sb-p.pl*ks,stroke:ink,"stroke-width":3},s2);
  const b0=p.bays[0];
  if(p.loft>0)el("rect",{x:sx,y:sy+p.loft*ks,width:sw,height:tks,fill:ink},s2);
  const tC=sy+(p.loft>0?p.loft*ks+tks:tks);
  el("rect",{x:sx,y:tC-tks,width:sw,height:tks,fill:ink,"fill-opacity":p.loft>0?0:1},s2);
  if(b0.k==="L"||b0.k==="D"){
    const ry=tC+p.rd*ks,hd=Math.min(b0.k==="L"?p.ln:p.sn,b0.space)*ks;
    el("circle",{cx:sx+sw*0.45,cy:ry,r:Math.max(3,12*ks),fill:ink},s2);
    el("path",{d:`M${sx+sw*.45},${ry} l-${sw*.18},${hd*.04} l${sw*.36},0 z`,fill:"none",stroke:ink,"stroke-width":1},s2);
    el("rect",{x:sx+sw*.45-sw*.18,y:ry+hd*.04,width:sw*.36,height:hd*.96,fill:b0.ok?"#6FB0F0":BAD,"fill-opacity":.4,stroke:ink2,"stroke-width":.8},s2);
    el("line",{x1:sx-14,y1:ry,x2:sx-14,y2:ry+b0.space*ks,stroke:b0.ok?GOOD:BAD,"stroke-width":2},s2);
    el("text",{x:sx-20,y:ry+b0.space*ks/2,"text-anchor":"end",fill:b0.ok?GOOD:BAD,"font-size":13,"font-family":M},s2,Math.round(b0.space)+" mm");
  }
  el("line",{x1:sx,y1:sb+14,x2:sx+sw,y2:sb+14,stroke:p.depthOK?GOOD:BAD,"stroke-width":2},s2);
  el("text",{x:sx+sw/2,y:sb+32,"text-anchor":"middle",fill:p.depthOK?GOOD:BAD,"font-size":13,"font-family":M},s2,`inside ${Math.round(p.di)} mm ${p.depthOK?"≥":"<"} ${Math.round(p.md)} for hangers`);
  $("seL").textContent=TN[b0.k];
  // table
  $("tb").innerHTML=p.bays.map((b,i)=>{
    const sp=(b.k==="L"||b.k==="D")?Math.round(b.space)+" mm":b.k==="S"?b.shelves+" shelves":Math.round(b.bank)+" mm + "+b.shelves+" sh.";
    const nd=(b.k==="L"||b.k==="D")?Math.round(b.need)+" mm":"–";
    const why=b.msgs.includes("span")?" (span)":b.msgs.includes("narrow")?" (narrow)":"";
    return `<tr><td>${i+1}</td><td>${TN[b.k]}</td><td>${Math.round(b.w)} mm</td><td>${sp}</td><td>${nd}</td><td>${b.items||"–"}</td><td class="${b.ok?'ok':'bad'}">${b.ok?"OK":"FAIL"+why}</td></tr>`}).join("")+
    `<tr><td>Depth</td><td>All</td><td>–</td><td>${Math.round(p.di)} mm</td><td>${Math.round(p.md)} mm</td><td>–</td><td class="${p.depthOK?'ok':'bad'}">${p.depthOK?"OK":"FAIL"}</td></tr>`;
  $("dtL").textContent=`${p.n} bays · ${Math.round(p.W)} × ${Math.round(p.H)} × ${Math.round(p.D)} mm`;
}
""")
