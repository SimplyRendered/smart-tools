APP = dict(
slug="beam-diagrams", title="Beam Shear & Moment Diagrams", h1="Beam Diagrams",
sub="Enter the span and loads. It draws the shear force and bending moment diagrams for a simply supported, overhanging or cantilever beam, and shows where the maximum really is.",
meta=[("Sheet","T-67"),("Method","Statics"),("Units","kN, m"),("By","@smart_tools_every_week")],
source="Method: static equilibrium (ΣV = 0, ΣM = 0), V = dM/dx; maximum span moment where shear changes sign. Simply supported peaks used for comparison: wL²/8 for a full-length uniform load, P·a·b/L for a point load (PL/4 only when it is central) — standard strength of materials texts (e.g. Gere & Goodno, Mechanics of Materials). Moment is drawn on the tension side. Statically determinate beams only; self-weight and load factors are not added. A learning and checking aid, not a structural design.",
inputs="""
      <label for="TY">Beam
        <select id="TY">
          <option value="ss" selected>Simply supported</option>
          <option value="oh">Overhang at right end</option>
          <option value="ca">Cantilever (fixed left)</option>
        </select>
      </label>
      <div class="row">
        <label for="L">Span L (m)<input id="L" type="number" step="0.1" value="6"></label>
        <label for="C">Overhang (m)<input id="C" type="number" step="0.1" value="1.5"></label>
      </div>
      <label for="W">Uniform load w, full length (kN/m)<input id="W" type="number" step="1" value="10"></label>
      <div class="row">
        <label for="P1">Point P1 (kN)<input id="P1" type="number" step="1" value="30"></label>
        <label for="A1">P1 from left (m)<input id="A1" type="number" step="0.1" value="1.5"></label>
      </div>
      <div class="row">
        <label for="P2">Point P2 (kN)<input id="P2" type="number" step="1" value="0"></label>
        <label for="A2">P2 from left (m)<input id="A2" type="number" step="0.1" value="4.5"></label>
      </div>
      <p class="note">Loads act downwards. Add self-weight to w yourself. The overhang box is used only for the overhang beam. A load placed past the end of the beam is moved to the end.</p>
""",
right="""
      <div class="readout">
        <div><b id="lA">Reaction A</b><span id="oA">–</span></div>
        <div><b id="lB">Reaction B</b><span id="oB">–</span></div>
        <div><b>Max shear</b><span id="oV">–</span></div>
        <div><b>Max moment</b><span id="oM" class="hi">–</span></div>
      </div>
      <div class="views">
        <div class="view full"><h2>Load · shear · moment <span id="vL"></span></h2><svg id="sv" viewBox="0 0 600 480" role="img" aria-label="Beam with loads, shear force diagram and bending moment diagram"></svg></div>
      </div>
      <div class="data"><h2>Can you add the peaks? <span id="dtL"></span></h2><div class="tablewrap"><table><thead><tr><th>Load</th><th>Its own peak kNm</th><th>Peak at m</th><th>At the real peak kNm</th></tr></thead><tbody id="tb"></tbody></table></div></div>
      <div class="data" style="border-top:1.5px solid var(--ink)"><h2>Values along the beam <span>sagging +, hogging −</span></h2><div class="tablewrap"><table><thead><tr><th>x (m)</th><th>Shear kN</th><th>Moment kNm</th></tr></thead><tbody id="t2"></tbody></table></div></div>
""",
css=".view.full svg{max-height:560px}",
js=r"""
window.addEventListener("resize",()=>render());
const num=(id,min,max,def)=>{const v=parseFloat($(id).value);return Number.isFinite(v)?Math.min(max,Math.max(min,v)):def};
function solve(type,L,C,w,loads){
  const T=type==="oh"?L+C:L;
  const ps=loads.filter(l=>l.P>0).map(l=>({P:l.P,a:Math.min(T,Math.max(0,l.a)),n:l.n}));
  const W=w*T+ps.reduce((s,l)=>s+l.P,0),M0=w*T*T/2+ps.reduce((s,l)=>s+l.P*l.a,0);
  let RA,RB=0,MF=0;
  if(type==="ca"){RA=W;MF=-M0}else{RB=M0/L;RA=W-RB}
  const V=x=>RA+(type!=="ca"&&x>L?RB:0)-w*x-ps.reduce((s,l)=>s+(x>l.a?l.P:0),0);
  const M=x=>MF+RA*x+(type!=="ca"&&x>L?RB*(x-L):0)-w*x*x/2-ps.reduce((s,l)=>s+(x>l.a?l.P*(x-l.a):0),0);
  const br=[...new Set([0,T,type==="oh"?L:T,...ps.map(l=>l.a)])].sort((a,b)=>a-b);
  const cand=[...br],e=1e-7;let vmax=0,vx=0;
  for(let i=0;i<br.length-1;i++){const s=br[i],t=br[i+1];if(t-s<2*e)continue;
    for(const x of [s+e,t-e]){const v=Math.abs(V(x));if(v>vmax+1e-6){vmax=v;vx=x}}
    if(w>0){const z=s+V(s+e)/w;if(z>s&&z<t)cand.push(z)}}
  let sag=0,sagx=0,hog=0,hogx=0;
  for(const x of cand){const m=M(x);if(m>sag+1e-6){sag=m;sagx=x}if(m<hog-1e-6){hog=m;hogx=x}}
  const hogGov=-hog>sag+1e-6,Mmax=hogGov?-hog:sag,Mx=hogGov?hogx:sagx;
  return {T,L,type,w,ps,RA,RB,MF,V,M,br,vmax,vx,sag,sagx,hog,hogx,Mmax,Mx,hogGov};
}
function calc(){
  const type=["ss","oh","ca"].includes($("TY").value)?$("TY").value:"ss";
  const L=num("L",0.5,30,6),C=num("C",0,15,1.5),w=num("W",0,200,0);
  const T=type==="oh"?L+C:L;
  return solve(type,L,C,w,[{P:num("P1",0,1000,0),a:num("A1",0,T,0),n:"P1"},{P:num("P2",0,1000,0),a:num("A2",0,T,0),n:"P2"}]);
}
const f1=v=>{if(!Number.isFinite(v))return "–";const r=Math.abs(v)<0.05?0:v;return r.toFixed(Math.abs(r)>=1000?0:1)};
function render(){
  const r=calc(),ink=css("--ink"),ink2=css("--ink-2"),red=css("--red"),blue=css("--blue"),sun=css("--sun"),M_="IBM Plex Mono, monospace";
  const ca=r.type==="ca";
  $("lA").textContent=ca?"Reaction":"Reaction A";$("lB").textContent=ca?"Fixing moment":"Reaction B";
  $("oA").textContent=f1(r.RA)+" kN";$("oB").textContent=ca?f1(-r.MF)+" kNm":f1(r.RB)+" kN";
  $("oV").textContent=f1(r.vmax)+" kN";$("oM").textContent=f1(r.Mmax)+" kNm";
  const s=$("sv");s.innerHTML="";const X=x=>50+x/r.T*500;
  const fs=window.innerWidth<500?1.3:1;
  const txt=(x,y,t,o={})=>{const a=Object.assign({x,y,fill:ink,"font-size":14,"font-family":M_},o);a["font-size"]*=fs;return el("text",a,s,t)};
  // beam and loads
  if(r.w>0){el("rect",{x:50,y:52,width:500,height:24,fill:blue,"fill-opacity":.16,stroke:blue},s);
    for(let i=0;i<=20;i++){const x=50+i*25;el("path",{d:`M${x} 54V74M${x-3} 69L${x} 75L${x+3} 69`,stroke:blue,fill:"none"},s)}
    txt(550,46,`w ${+r.w.toFixed(1)} kN/m`,{"text-anchor":"end",fill:blue,"font-size":13})}
  r.ps.forEach((p,i)=>{const x=X(p.a),top=i&&Math.abs(X(r.ps[0].a)-x)<110?34:20;
    el("path",{d:`M${x} ${top+6}V74M${x-5} 66L${x} 76L${x+5} 66`,stroke:red,"stroke-width":3,fill:"none"},s);
    txt(Math.min(520,Math.max(80,x)),top,`${p.n} ${+p.P.toFixed(1)} kN`,{"text-anchor":"middle",fill:red,"font-size":13})});
  el("rect",{x:50,y:78,width:500,height:8,fill:ink},s);
  const tri=x=>el("path",{d:`M${x} 86l-10 15h20z`,fill:"none",stroke:ink,"stroke-width":2},s);
  if(ca){el("rect",{x:36,y:60,width:14,height:48,fill:ink2},s)}else{tri(50);tri(X(r.L));txt(50,116,"A",{"text-anchor":"middle"});txt(X(r.L),116,"B",{"text-anchor":"middle"})}
  txt(300,116,r.type==="oh"?`span ${+r.L.toFixed(2)} m + overhang ${+(r.T-r.L).toFixed(2)} m`:`${+r.L.toFixed(2)} m`,{"text-anchor":"middle",fill:ink2,"font-size":13});
  // sample points
  const xs=[];for(let i=0;i<=200;i++)xs.push(r.T*i/200);
  for(const b of r.br){xs.push(Math.max(0,b-1e-6),Math.min(r.T,b+1e-6))}xs.sort((a,b)=>a-b);
  // shear
  const V0=210,vk=58/Math.max(r.vmax,1e-9);
  txt(550,138,"Shear (kN)",{fill:ink2,"font-size":13,"text-anchor":"end"});
  const vp=xs.map(x=>{const v=x<=0?r.V(1e-7):x>=r.T?r.V(r.T-1e-7):r.V(x);return [X(x),V0-v*vk]});
  el("path",{d:`M50 ${V0}`+vp.map(p=>`L${p[0]} ${p[1]}`).join("")+`L550 ${V0}Z`,fill:blue,"fill-opacity":.22,stroke:blue,"stroke-width":2},s);
  el("line",{x1:50,x2:550,y1:V0,y2:V0,stroke:ink},s);
  const va=r.V(r.vx);txt(Math.min(500,Math.max(54,X(r.vx)+5)),va>=0?V0-Math.abs(va)*vk-5:V0+Math.abs(va)*vk+15,f1(va),{"font-size":13});
  // moment (sagging below the line)
  const top=316,H=128,tot=Math.max(r.sag-r.hog,1e-9),mk=H/tot,M0=top+(-r.hog)*mk;
  txt(8,298,"Moment (kNm), tension side",{fill:ink2,"font-size":13});
  el("path",{d:`M50 ${M0}`+xs.map(x=>`L${X(x)} ${M0+r.M(x<=0?1e-7:x>=r.T?r.T-1e-7:x)*mk}`).join("")+`L550 ${M0}Z`,fill:sun,"fill-opacity":.25,stroke:sun,"stroke-width":2.5},s);
  el("line",{x1:50,x2:550,y1:M0,y2:M0,stroke:ink},s);
  if(r.Mmax>0){const mx=X(r.Mx),my=M0+r.M(r.Mx<=0?1e-7:r.Mx)*mk;
    el("line",{x1:mx,x2:mx,y1:92,y2:my,stroke:red,"stroke-dasharray":"5 4","stroke-width":1.5},s);
    el("circle",{cx:mx,cy:my,r:5,fill:red},s);
    txt(Math.min(470,Math.max(130,mx)),466,`max ${f1(r.Mmax)} kNm at ${r.Mx.toFixed(2)} m`,{"text-anchor":"middle",fill:red,"font-size":15})}
  $("vL").textContent=r.type==="ss"?"simply supported":r.type==="oh"?"overhanging":"cantilever";
  // table: add the peaks?
  const cases=[];if(r.w>0)cases.push({n:`w = ${+r.w.toFixed(1)} kN/m`,w:r.w,ps:[]});
  r.ps.forEach(p=>cases.push({n:`${p.n} = ${+p.P.toFixed(1)} kN at ${+p.a.toFixed(2)} m`,w:0,ps:[p]}));
  const C=r.T-r.L;let sumPk=0,sumAt=0,quick=0;
  const rows=cases.map(c=>{const q=solve(r.type,r.L,C,c.w,c.ps);const at=r.M(r.Mx<=0?1e-7:r.Mx);const here=q.M(r.Mx<=0?1e-7:r.Mx);
    sumPk+=q.Mmax;sumAt+=here;quick+=c.w?c.w*r.L*r.L/8:c.ps[0].P*r.L/4;
    return `<tr><td>${c.n}</td><td>${f1(q.Mmax)}</td><td>${q.Mx.toFixed(2)}</td><td>${f1(Math.abs(here))}</td></tr>`});
  rows.push(`<tr class="now"><td>All together</td><td>${f1(sumPk)} if added</td><td>${r.Mx.toFixed(2)}</td><td>${f1(r.Mmax)}</td></tr>`);
  if(r.type==="ss")rows.push(`<tr><td>Shortcut wL²/8 + ΣPL/4</td><td class="${quick>r.Mmax+0.05?'bad':''}">${f1(quick)}</td><td>mid-span</td><td>${r.Mmax>0?(quick>=r.Mmax?"+":"−")+Math.abs((quick/r.Mmax-1)*100).toFixed(0)+" %":"–"}</td></tr>`);
  $("tb").innerHTML=rows.join("");
  $("dtL").textContent=r.hogGov?"hogging governs":"sagging governs";
  const st=[];for(let i=0;i<=10;i++){const x=r.T*i/10,xx=Math.min(r.T-1e-7,Math.max(1e-7,x));st.push(`<tr><td>${x.toFixed(2)}</td><td>${f1(r.V(xx))}</td><td>${f1(r.M(xx))}</td></tr>`)}
  $("t2").innerHTML=st.join("");
}
""")
