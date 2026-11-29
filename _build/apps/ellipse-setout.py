APP = dict(
slug="ellipse-setout", title="Ellipse Setting-out", h1="Ellipse Setting-out",
sub="Enter the long and short axes of an oval room, pond, pergola or table. It gives the pin spacing and string length, the trammel marks, ordinates from the centre and the true perimeter, and shows how far a four-arc oval strays.",
meta=[("Sheet","T-66"),("Method","String, trammel, ordinates"),("Units","m"),("By","@smart_tools_every_week")],
source="Semi-axes a (long) and b (short); foci at ±c with c = √(a² − b²). Gardener's method: a closed string of length 2a + 2c round two pins 2c apart. Trammel: pencil to the slider on the long axis = b, pencil to the slider on the short axis = a. Ordinates: y = b √(1 − x² ÷ a²). Perimeter: numerical integral of √(a² sin²t + b² cos²t), checked against Ramanujan's second approximation. Four-arc oval: E on the line from the end of the short axis to the end of the long axis with the length from the short end equal to a − b; the perpendicular bisector of the rest of that line meets the axes at the two arc centres (standard drafting construction; see Giesecke et al., Technical Drawing). Gap = radial distance between the arcs and the true ellipse.",
inputs="""
      <div class="row">
        <label for="LA">Long axis m<input id="LA" type="number" step="0.5" value="8"></label>
        <label for="LB">Short axis m<input id="LB" type="number" step="0.5" value="3"></label>
      </div>
      <label for="OS">Ordinate spacing m<input id="OS" type="number" step="0.25" value="0.5"></label>
      <label for="PA">Pencil position (degrees)<input id="PA" type="range" min="0" max="180" step="1" value="50"></label>
      <label for="OV">Show the four-arc oval
        <select id="OV"><option value="1" selected>Yes, dashed</option><option value="0">No</option></select>
      </label>
      <p class="note">The long axis lies along the horizontal. If you enter the short axis larger than the long one the two are swapped. The pencil slider moves the pencil round the true ellipse so you can see the string stay taut: the two string legs always add up to the long axis.</p>
""",
right="""
      <div class="readout">
        <div><b>Pin spacing</b><span id="oF" class="hi">–</span></div>
        <div><b>String loop</b><span id="oS">–</span></div>
        <div><b>Perimeter</b><span id="oP">–</span></div>
        <div><b>Four-arc gap</b><span id="oG">–</span></div>
      </div>
      <div class="views">
        <div class="view full"><h2>Ellipse <span id="elL"></span></h2><svg id="ev" viewBox="0 0 600 330" role="img" aria-label="Ellipse with foci, string, ordinates and four-arc oval"></svg></div>
      </div>
      <div class="data"><h2>Ordinates from the centre <span id="dtL"></span></h2><div class="tablewrap"><table><thead><tr><th>x from centre</th><th>y true</th><th>y four-arc</th><th>Gap mm</th></tr></thead><tbody id="tb"></tbody></table></div></div>
      <div class="data"><h2>Perimeter, four ways <span id="dt2L"></span></h2><div class="tablewrap"><table><thead><tr><th>Method</th><th>Perimeter m</th><th>Error</th></tr></thead><tbody id="tb2"></tbody></table></div></div>
""",
css=".view.full svg{max-height:420px}",
js=r"""
const num=(id,min,max,def)=>{const v=parseFloat($(id).value);return Number.isFinite(v)?Math.min(max,Math.max(min,v)):def};
function arcs(a,b){
  const ab=Math.hypot(a,b),t=(a-b)/ab;            // E from B towards A by a-b
  const Ex=a*t,Ey=b+(0-b)*t;
  const den=Ex-a,c1=Math.abs(den)<1e-12?0:(Ex*Ex+Ey*Ey-a*a)/(2*den);
  const c2=Math.abs(Ey)<1e-12?0:(Ex*Ex+Ey*Ey-a*a)/(2*Ey);
  const R1=a-c1,R2=b-c2,d=Math.hypot(c1,c2)||1e-9;
  let Jx,Jy;if(R2-R1>1e-9){const ux=(c1-0)/d,uy=(0-c2)/d;Jx=R1*ux+c1;Jy=R1*uy}else{Jx=0;Jy=b}
  return {c1,c2,R1,R2,Jx,Jy};
}
function arcY(g,x){ // y of the four-arc curve in the first quadrant
  if(x<=g.Jx+1e-12)return g.c2+Math.sqrt(Math.max(0,g.R2*g.R2-x*x));
  return Math.sqrt(Math.max(0,g.R1*g.R1-(x-g.c1)*(x-g.c1)));
}
function calc(){
  let A=num("LA",0.2,200,8),B=num("LB",0.1,200,3);if(B>A){const t=A;A=B;B=t}
  const p={a:A/2,b:Math.max(B/2,A/40)};
  p.os=Math.max(num("OS",0.01,50,0.5),p.a/40);
  p.c=Math.sqrt(Math.max(0,p.a*p.a-p.b*p.b));p.ecc=p.c/p.a;
  p.loop=2*p.a+2*p.c;
  const N=4000;let s=0;for(let i=0;i<N;i++){const t=(i+.5)*Math.PI/2/N;s+=Math.sqrt(p.a*p.a*Math.sin(t)**2+p.b*p.b*Math.cos(t)**2)}
  p.per=4*s*Math.PI/2/N;
  const h=((p.a-p.b)/(p.a+p.b))**2;
  p.ram=Math.PI*(p.a+p.b)*(1+3*h/(10+Math.sqrt(4-3*h)));
  p.simple=Math.PI*(p.a+p.b);p.rms=2*Math.PI*Math.sqrt((p.a*p.a+p.b*p.b)/2);
  p.area=Math.PI*p.a*p.b;
  p.g=arcs(p.a,p.b);
  // max gap
  let gap=0;const M=720;
  for(let i=0;i<=M;i++){
    // sample the arcs by angle and compare radially with the ellipse
    const aJ=Math.atan2(p.g.Jy,p.g.Jx-p.g.c1),bJ=Math.atan2(p.g.Jy-p.g.c2,p.g.Jx);
    const pts=[[p.g.c1+p.g.R1*Math.cos(aJ*i/M),p.g.R1*Math.sin(aJ*i/M)],[p.g.R2*Math.cos(bJ+(Math.PI/2-bJ)*i/M),p.g.c2+p.g.R2*Math.sin(bJ+(Math.PI/2-bJ)*i/M)]];
    pts.forEach(([qx,qy])=>{const psi=Math.atan2(qy,qx),re=1/Math.sqrt(Math.cos(psi)**2/p.a**2+Math.sin(psi)**2/p.b**2);gap=Math.max(gap,Math.abs(Math.hypot(qx,qy)-re))})}
  p.gap=gap;
  p.pa=num("PA",0,180,50)*Math.PI/180;
  return p;
}
function render(){
  const p=calc(),ink=css("--ink"),ink2=css("--ink-2"),red=css("--red"),blue=css("--blue"),rule=css("--rule"),sheet=css("--sheet");
  const M="IBM Plex Mono, monospace",ALT="#E8913A";
  $("oF").textContent=fmt(2*p.c,2)+" m";$("oS").textContent=fmt(p.loop,2)+" m";$("oP").textContent=fmt(p.per,2)+" m";
  $("oG").textContent=fmt(p.gap*1000,0)+" mm";
  const sv=$("ev");sv.innerHTML="";
  const k=Math.min(230/p.a,150/p.b),cx=300,cy=44+p.b*k+20,H=Math.round(cy+p.b*k+80);
  sv.setAttribute("viewBox","0 0 600 "+H);
  const X=x=>cx+x*k,Y=y=>cy-y*k;
  // ordinates
  for(let x=p.os;x<p.a-1e-9;x+=p.os){const y=p.b*Math.sqrt(Math.max(0,1-x*x/(p.a*p.a)));
    [x,-x].forEach(xx=>el("line",{x1:X(xx),y1:Y(0),x2:X(xx),y2:Y(y),stroke:rule,"stroke-width":1},sv));
    [x,-x].forEach(xx=>el("line",{x1:X(xx),y1:Y(0),x2:X(xx),y2:Y(-y),stroke:rule,"stroke-width":1},sv))}
  // axes
  el("line",{x1:X(-p.a)-14,y1:cy,x2:X(p.a)+14,y2:cy,stroke:ink2,"stroke-width":1,"stroke-dasharray":"8 4"},sv);
  el("line",{x1:cx,y1:Y(p.b)-14,x2:cx,y2:Y(-p.b)+14,stroke:ink2,"stroke-width":1,"stroke-dasharray":"8 4"},sv);
  // four-arc
  if($("OV").value==="1"){const g=p.g;
    const half=(sgn)=>{const arr=[];for(let i=0;i<=240;i++){const x=p.a*(1-i/240);arr.push([x,sgn*arcY(g,x)])}for(let i=0;i<=240;i++){const x=-p.a*(i/240);arr.push([x,sgn*arcY(g,-x)])}return arr};
    [1,-1].forEach(sg=>el("polyline",{points:half(sg).map(([x,y])=>`${X(x)},${Y(y)}`).join(" "),fill:"none",stroke:ALT,"stroke-width":2.5,"stroke-dasharray":"7 4"},sv));
  }
  // true ellipse
  const pts=[];for(let i=0;i<=240;i++){const t=i/240*2*Math.PI;pts.push(`${X(p.a*Math.cos(t))},${Y(p.b*Math.sin(t))}`)}
  el("polygon",{points:pts.join(" "),fill:"rgba(74,144,217,.10)",stroke:ink,"stroke-width":3},sv);
  // foci + string
  const Px=p.a*Math.cos(p.pa),Py=p.b*Math.sin(p.pa);
  if(p.c>1e-6){
    el("polyline",{points:`${X(-p.c)},${Y(0)} ${X(Px)},${Y(Py)} ${X(p.c)},${Y(0)}`,fill:"none",stroke:red,"stroke-width":2.5},sv);
    [-p.c,p.c].forEach((f,i)=>{el("circle",{cx:X(f),cy:cy,r:6,fill:red},sv);el("text",{x:X(f),y:cy+24,"text-anchor":"middle",fill:red,"font-size":14,"font-family":M},sv,"F"+(i+1))});
  }else el("circle",{cx:cx,cy:cy,r:6,fill:red},sv);
  el("circle",{cx:X(Px),cy:Y(Py),r:6,fill:sheet,stroke:red,"stroke-width":3},sv);
  const d1=Math.hypot(Px+p.c,Py),d2=Math.hypot(Px-p.c,Py);
  el("text",{x:300,y:H-38,"text-anchor":"middle",fill:ink,"font-size":14,"font-family":M},sv,`string legs ${fmt(d1,2)} + ${fmt(d2,2)} = ${fmt(d1+d2,2)} m = long axis`);
  el("text",{x:300,y:H-14,"text-anchor":"middle",fill:ink2,"font-size":13,"font-family":M},sv,`2a = ${fmt(2*p.a,2)} m · 2b = ${fmt(2*p.b,2)} m · trammel marks ${fmt(p.a,2)} and ${fmt(p.b,2)} m`);
  $("elL").textContent=$("OV").value==="1"?"dashed = four-arc oval":"true ellipse";
  // tables
  const rows=[];for(let x=0;x<p.a-1e-9&&rows.length<40;x+=p.os)rows.push(x);rows.push(p.a);
  $("tb").innerHTML=rows.map(x=>{const y=p.b*Math.sqrt(Math.max(0,1-x*x/(p.a*p.a))),ya=arcY(p.g,x);return `<tr><td>${fmt(x,3)}</td><td>${fmt(y,3)}</td><td>${fmt(ya,3)}</td><td>${fmt((ya-y)*1000,0)}</td></tr>`}).join("");
  $("dtL").textContent=`every ${fmt(p.os,2)} m, each side of centre, both above and below the axis`;
  const er=v=>fmt((v-p.per)/p.per*100,2)+"%";
  $("tb2").innerHTML=`<tr class="now"><td>Exact (integral)</td><td>${fmt(p.per,3)}</td><td>–</td></tr>`
    +`<tr><td>Ramanujan II</td><td>${fmt(p.ram,3)}</td><td>${er(p.ram)}</td></tr>`
    +`<tr><td>π (a + b)</td><td>${fmt(p.simple,3)}</td><td class="${Math.abs(p.simple-p.per)/p.per>.01?"bad":"ok"}">${er(p.simple)}</td></tr>`
    +`<tr><td>2π √((a² + b²) ÷ 2)</td><td>${fmt(p.rms,3)}</td><td class="${Math.abs(p.rms-p.per)/p.per>.01?"bad":"ok"}">${er(p.rms)}</td></tr>`;
  $("dt2L").textContent=`area ${fmt(p.area,2)} m² · eccentricity ${fmt(p.ecc,3)}`;
}
""")
