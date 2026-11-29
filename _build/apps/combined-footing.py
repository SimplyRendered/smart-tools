APP = dict(
slug="combined-footing", title="Combined Footing Sizing", h1="Combined Footing Sizing",
sub="Enter two column loads, the spacing and the safe bearing capacity. It places the footing so the soil pressure stays even, gives its length and width, and draws the shear and bending moment.",
meta=[("Sheet","T-65"),("Method","Resultant at centroid"),("Units","kN, m"),("By","@smart_tools_every_week")],
source="Preliminary sizing, service loads, rectangular footing. The footing length is made so the centroid of the footing coincides with the resultant of the column loads: x̄ = P2·S ÷ (P1 + P2) from column 1, L = 2 (d1 + x̄), width B = (P1 + P2)(1 + self-weight %) ÷ (q × L). Off-centre loads give pressure p = P ÷ (B·L) × (1 ± 6e ÷ L), or 2P ÷ (3B(L/2 − e)) once e exceeds L/6 (e.g. B. M. Das, Principles of Foundation Engineering, combined footings; IS 456:2000 cl. 34 for structural design of footings). Shear and moment come from a strip loaded by the column loads and the uniform soil reaction. This tool is for early sizing only: a structural engineer must check punching shear, beam shear, reinforcement and settlement.",
inputs="""
      <div class="row">
        <label for="P1">Column 1 load kN<input id="P1" type="number" step="50" value="600"></label>
        <label for="P2">Column 2 load kN<input id="P2" type="number" step="50" value="900"></label>
      </div>
      <label for="S">Column spacing m (centre to centre)<input id="S" type="number" step="0.25" value="4"></label>
      <div class="row">
        <label for="C1">Column 1 size mm<input id="C1" type="number" step="50" value="400"></label>
        <label for="C2">Column 2 size mm<input id="C2" type="number" step="50" value="400"></label>
      </div>
      <label for="D1">Column 1 centre to footing edge m<input id="D1" type="number" step="0.05" value="0.2"></label>
      <div class="row">
        <label for="Q">Safe bearing kN/m²<input id="Q" type="number" step="10" value="150"></label>
        <label for="SW">Self-weight %<input id="SW" type="number" step="1" value="10"></label>
      </div>
      <p class="note">Set column 1 centre to the footing edge equal to half the column size when column 1 sits on the property line (200 mm for a 400 mm column). Loads are service (unfactored) loads. The footing length is rounded up to 50 mm and the width to 50 mm. Use the safe bearing capacity from your soil report.</p>
""",
right="""
      <div class="readout">
        <div><b>Length</b><span id="oL" class="hi">–</span></div>
        <div><b>Width</b><span id="oB">–</span></div>
        <div><b>Peak pressure</b><span id="oQ">–</span></div>
        <div><b>Max hogging</b><span id="oM">–</span></div>
      </div>
      <div id="warn" style="padding:10px 16px;border-bottom:1.5px solid var(--ink)" hidden></div>
      <div class="views">
        <div class="view full"><h2>Plan <span id="plL"></span></h2><svg id="pl" viewBox="0 0 600 230" role="img" aria-label="Plan of the combined footing with columns and property line"></svg></div>
        <div class="view full"><h2>Soil pressure, shear and moment <span id="scL"></span></h2><svg id="sc" viewBox="0 0 600 500" role="img" aria-label="Footing section with soil pressure, shear force and bending moment diagrams"></svg></div>
      </div>
      <div class="data"><h2>Where to place the footing <span id="dtL"></span></h2><div class="tablewrap"><table><thead><tr><th>Placement</th><th>Load offset e</th><th>Peak kN/m²</th><th>Min kN/m²</th><th>Result</th></tr></thead><tbody id="tb"></tbody></table></div></div>
      <div class="data"><h2>Shear and moment at the columns <span id="dt2L"></span></h2><div class="tablewrap"><table><thead><tr><th>Section</th><th>x from edge</th><th>Shear kN</th><th>Moment kNm</th></tr></thead><tbody id="tb2"></tbody></table></div></div>
""",
css=".view.full svg{max-height:560px}",
js=r"""
const num=(id,min,max,def)=>{const v=parseFloat($(id).value);return Number.isFinite(v)?Math.min(max,Math.max(min,v)):def};
const up=(x,s)=>Math.ceil(x/s-1e-9)*s;
function pressure(P,B,L,e,sgn){ // returns {max,min,tri,len} ; e>=0 offset, sgn=+1 heavier at right end
  if(e<=L/6+1e-9){const a=P/(B*L);return {max:a*(1+6*e/L),min:a*(1-6*e/L),tri:false}}
  const m=2*P/(3*B*Math.max(1e-6,L/2-e));return {max:m,min:0,tri:true,len:3*(L/2-e)};
}
function calc(){
  const p={P1:num("P1",10,50000,600),P2:num("P2",10,50000,900),S:num("S",1,15,4),c1:num("C1",200,1500,400)/1000,c2:num("C2",200,1500,400)/1000,
    q:num("Q",30,1000,150),sw:num("SW",0,40,10)};
  p.d1=Math.max(p.c1/2,num("D1",0,5,0.2));
  p.Pt=p.P1+p.P2;p.Pd=p.Pt*(1+p.sw/100);
  p.xb=p.P2*p.S/p.Pt;
  p.Lreq=2*(p.d1+p.xb);p.L=up(Math.max(p.Lreq,p.d1+p.S+p.c2/2),0.05);
  p.xR=p.d1+p.xb;p.e=p.xR-p.L/2;       // signed offset of load resultant from footing centre
  const ef=Math.min(Math.abs(p.e),p.L/6);   // rounding the length can leave a small offset: widen to cover it
  p.B=up(p.Pd*(1+6*ef/p.L)/(p.q*p.L),0.05);
  p.pr=pressure(p.Pd,p.B,p.L,Math.abs(p.e));
  p.x1=p.d1;p.x2=p.d1+p.S;p.proj2=p.L-p.x2;
  p.ok=p.proj2>=p.c2/2-1e-9;
  p.w=p.Pt/p.L;                         // net upward strip load, kN/m
  // alternative: footing centred on the two columns
  p.e2=p.xb-p.S/2;p.alt=pressure(p.Pd,p.B,p.L,Math.abs(p.e2));
  p.altB=up(p.Pd/(p.q*p.L),0.05);
  const w=p.w,x1=p.x1,x2=p.x2,L=p.L;
  p.V=x=>w*x-(x>x1?p.P1:0)-(x>x2?p.P2:0);
  p.Mf=x=>w*x*x/2-(x>x1?p.P1*(x-x1):0)-(x>x2?p.P2*(x-x2):0);
  p.x0=p.P1/w; // zero shear between columns
  p.x0in=p.x0>x1&&p.x0<x2;
  p.Mhog=p.x0in?-p.Mf(p.x0):0;
  p.Mcl1=p.Mf(x1),p.Mcl2=p.Mf(x2);
  p.Vmax=Math.max(Math.abs(w*x1),Math.abs(w*x1-p.P1),Math.abs(w*x2-p.P1),Math.abs(w*x2-p.P1-p.P2),Math.abs(w*L-p.Pt));
  return p;
}
function render(){
  const p=calc(),ink=css("--ink"),ink2=css("--ink-2"),red=css("--red"),blue=css("--blue"),rule=css("--rule"),sheet=css("--sheet");
  const M="IBM Plex Mono, monospace",SOIL="#4A90D9",ALT="#E8913A";
  $("oL").textContent=fmt(p.L,2)+" m";$("oB").textContent=fmt(p.B,2)+" m";
  $("oQ").textContent=fmt(p.pr.max,0)+" kN/m²";$("oQ").className=p.pr.max>p.q*1.001?"bad":"ok";
  $("oM").textContent=p.x0in?fmt(p.Mhog,0)+" kNm":"–";
  const wn=$("warn");
  if(!p.ok){wn.hidden=false;wn.innerHTML='<span class="pill bad">Column 2 outside</span> The load resultant is too close to column 1 for a rectangular footing. Increase the distance from column 1 to the edge, or use a trapezoidal or strap footing.'}
  else if(p.pr.max>p.q*1.001){wn.hidden=false;wn.innerHTML='<span class="pill warn">Pressure over limit</span> Rounding the sizes leaves the peak slightly above the safe bearing. Raise the self-weight % or the width.'}
  else wn.hidden=true;
  // plan
  const s1=$("pl");s1.innerHTML="";
  const kp=Math.min(440/p.L,130/p.B),ox=(600-p.L*kp)/2,oy=40,Bw=p.B*kp;
  const bx=x=>ox+x*kp;
  el("rect",{x:ox,y:oy,width:p.L*kp,height:Bw,fill:"rgba(74,144,217,.18)",stroke:ink,"stroke-width":2},s1);
  const cw=[[p.x1,p.c1],[p.x2,p.c2]];
  cw.forEach(([x,c],i)=>{el("rect",{x:bx(x)-c*kp/2,y:oy+Bw/2-c*kp/2,width:c*kp,height:c*kp,fill:ink,opacity:.85},s1);
    el("text",{x:bx(x),y:oy+Bw/2+c*kp/2+16,"text-anchor":"middle",fill:ink,"font-size":14,"font-family":M},s1,"C"+(i+1))});
  el("line",{x1:bx(p.xR),y1:oy-12,x2:bx(p.xR),y2:oy+Bw+12,stroke:red,"stroke-width":2,"stroke-dasharray":"6 4"},s1);
  el("text",{x:bx(p.xR),y:oy-18,"text-anchor":"middle",fill:red,"font-size":13,"font-family":M},s1,"resultant R");
  if(p.d1<=p.c1/2+1e-6){el("line",{x1:ox,y1:oy-24,x2:ox,y2:oy+Bw+24,stroke:red,"stroke-width":3},s1);
    el("text",{x:ox-8,y:oy+Bw+40,"text-anchor":"start",fill:red,"font-size":13,"font-family":M},s1,"property line")}
  const dy=oy+Bw+26;
  el("line",{x1:ox,y1:dy,x2:ox+p.L*kp,y2:dy,stroke:ink2},s1);
  el("text",{x:300,y:dy+Math.min(20,0)+30,"text-anchor":"middle",fill:ink,"font-size":14,"font-family":M},s1,`${fmt(p.L,2)} m × ${fmt(p.B,2)} m`);
  s1.setAttribute("viewBox","0 0 600 "+Math.round(dy+44));
  $("plL").textContent=`S = ${fmt(p.S,2)} m · R at ${fmt(p.xR,2)} m from the edge`;
  // section view
  const s2=$("sc");s2.innerHTML="";
  const k=440/p.L,X=x=>80+x*k;
  // columns + footing
  const fy=84;
  [[p.x1,p.c1,p.P1,"P1"],[p.x2,p.c2,p.P2,"P2"]].forEach(([x,c,P,n])=>{
    el("rect",{x:X(x)-Math.max(c*k,6)/2,y:44,width:Math.max(c*k,6),height:fy-44,fill:ink,opacity:.85},s2);
    el("line",{x1:X(x),y1:12,x2:X(x),y2:42,stroke:red,"stroke-width":3},s2);
    el("path",{d:`M${X(x)-6},34 L${X(x)},44 L${X(x)+6},34 Z`,fill:red},s2);
    el("text",{x:X(x),y:10,"text-anchor":"middle",fill:red,"font-size":14,"font-family":M},s2,`${n} ${fmt(P,0)}`)});
  el("rect",{x:X(0),y:fy,width:p.L*k,height:16,fill:"rgba(140,150,160,.45)",stroke:ink,"stroke-width":1.5},s2);
  // soil pressure
  const h0=34,yb=fy+16;
  el("rect",{x:X(0),y:yb,width:p.L*k,height:h0,fill:SOIL,opacity:.45},s2);
  const hs=h0/(p.Pd/(p.B*p.L)),sgn=p.e2>=0?1:-1;
  let pts;const a=p.Pd/(p.B*p.L);
  const hh=v=>Math.min(70,v*hs);
  if(!p.alt.tri){const l=a*(1-sgn*6*Math.abs(p.e2)/p.L),r=a*(1+sgn*6*Math.abs(p.e2)/p.L);pts=[[0,0],[0,hh(l)],[p.L,hh(r)],[p.L,0]]}
  else{const t=p.alt.len;pts=sgn>0?[[p.L-t,0],[p.L,hh(p.alt.max)],[p.L,0]]:[[0,0],[0,hh(p.alt.max)],[t,0]]}
  el("polygon",{points:pts.map(([x,h])=>`${X(x)},${yb+h}`).join(" "),fill:"none",stroke:ALT,"stroke-width":2.5,"stroke-dasharray":"7 4"},s2);
  el("text",{x:X(p.L/2),y:yb+h0/2+5,"text-anchor":"middle",fill:ink,"font-size":14,"font-family":M},s2,`even ${fmt(p.Pd/(p.B*p.L),0)} kN/m²`);
  el("text",{x:X(p.L)+6,y:yb+hh(p.alt.max)+4,"text-anchor":"start",fill:ALT,"font-size":13,"font-family":M},s2,"");
  el("text",{x:80,y:yb+h0+34,fill:ALT,"font-size":13,"font-family":M},s2,`dashed: footing centred on the columns, peak ${fmt(p.alt.max,0)} kN/m²`);
  // shear
  const y0=268,VA=48,sv=p.Vmax||1;
  el("text",{x:80,y:y0-VA-8,fill:ink2,"font-size":13,"font-family":M},s2,"Shear V (kN)");
  el("line",{x1:X(0),y1:y0,x2:X(p.L),y2:y0,stroke:ink2},s2);
  const vp=[],N=240;for(let i=0;i<=N;i++){const x=p.L*i/N;vp.push([x,p.V(x+(i===N?-1e-9:1e-9))])}
  const vpts=[`${X(0)},${y0}`,...vp.map(([x,v])=>`${X(x)},${y0-v/sv*VA}`),`${X(p.L)},${y0}`].join(" ");
  el("polygon",{points:vpts,fill:SOIL,opacity:.35,stroke:SOIL,"stroke-width":1.5},s2);
  [[p.x1,"left"],[p.x2,"left"]].forEach(([x],i)=>{const v1=p.V(x-1e-9),v2=p.V(x+1e-9);
    el("text",{x:X(x)-4,y:y0-v1/sv*VA+(v1>=0?-5:14),"text-anchor":"end",fill:ink,"font-size":13,"font-family":M},s2,fmt(v1,0));
    el("text",{x:X(x)+4,y:y0-v2/sv*VA+(v2>=0?-5:14),"text-anchor":"start",fill:ink,"font-size":13,"font-family":M},s2,fmt(v2,0))});
  // moment (sagging down = tension side)
  const y1=420,mv=[];let mmax=1e-6;for(let i=0;i<=N;i++){const x=p.L*i/N,m=p.Mf(x);mv.push([x,m]);mmax=Math.max(mmax,Math.abs(m))}
  el("text",{x:80,y:y1-VA-24,fill:ink2,"font-size":13,"font-family":M},s2,"Moment M (kNm), tension side down");
  el("line",{x1:X(0),y1:y1,x2:X(p.L),y2:y1,stroke:ink2},s2);
  el("polygon",{points:[`${X(0)},${y1}`,...mv.map(([x,m])=>`${X(x)},${y1+m/mmax*VA}`),`${X(p.L)},${y1}`].join(" "),fill:red,opacity:.3,stroke:red,"stroke-width":1.5},s2);
  if(p.x0in)el("text",{x:X(p.x0),y:y1-p.Mhog/mmax*VA-6,"text-anchor":"middle",fill:ink,"font-size":13,"font-family":M},s2,"−"+fmt(p.Mhog,0));
  const mc=[[p.x1,p.Mcl1],[p.x2,p.Mcl2]];
  mc.forEach(([x,m])=>{if(Math.abs(m)>0.5)el("text",{x:X(x),y:y1+m/mmax*VA+(m>=0?16:-6),"text-anchor":"middle",fill:ink,"font-size":13,"font-family":M},s2,fmt(m,0))});
  el("text",{x:300,y:492,"text-anchor":"middle",fill:ink2,"font-size":13,"font-family":M},s2,"strip loaded by P1, P2 and an even soil reaction w = "+fmt(p.w,0)+" kN/m");
  $("scL").textContent="service loads";
  // tables
  const rowP=(name,e,pr,note,cls)=>`<tr${cls}><td>${name}</td><td>${fmt(Math.abs(e),2)} m</td><td class="${pr.max>p.q*1.001?"bad":"ok"}">${fmt(pr.max,0)}</td><td>${fmt(pr.min,0)}</td><td>${note}</td></tr>`;
  $("tb").innerHTML=rowP("Resultant at footing centre",p.e,p.pr,"even pressure",' class="now"')
    +rowP("Footing centred on the columns",p.e2,p.alt,p.alt.max>p.q*1.001?`${fmt(p.alt.max/p.q,2)}× the safe value`:"within limit","");
  $("dtL").textContent=`safe bearing ${fmt(p.q,0)} kN/m² · same ${fmt(p.L,2)} × ${fmt(p.B,2)} m footing`;
  const Vs=x=>[fmt(p.V(x-1e-9),0),fmt(p.V(x+1e-9),0)];
  const r1=Vs(p.x1),r2=Vs(p.x2);
  $("tb2").innerHTML=`<tr><td>Column 1</td><td>${fmt(p.x1,2)} m</td><td>${r1[0]} / ${r1[1]}</td><td>${fmt(p.Mcl1,1)}</td></tr>`
    +(p.x0in?`<tr class="now"><td>Zero shear</td><td>${fmt(p.x0,2)} m</td><td>0</td><td>${fmt(-p.Mhog,1)}</td></tr>`:"")
    +`<tr><td>Column 2</td><td>${fmt(p.x2,2)} m</td><td>${r2[0]} / ${r2[1]}</td><td>${fmt(p.Mcl2,1)}</td></tr>`;
  $("dt2L").textContent="left / right of each column · sagging +, hogging −";
}
""")
