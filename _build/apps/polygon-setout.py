APP = dict(
slug="polygon-setout", title="Polygon Pavilion Setting-out", h1="Polygon Setting-out",
sub="Set out a regular polygon pavilion, gazebo, kiosk or bay: pick the number of sides and one size. Get the radius to every corner, the across-flats size, the mitre angle for the beams, the area and site coordinates.",
meta=[("Sheet","T-59"),("Method","Regular polygon geometry"),("Units","m, degrees"),("By","@smart_tools_every_week")],
source="Regular polygon with n sides of length s (first-principles geometry, as in any mensuration or setting-out text): circumradius R = s ÷ (2 sin(180°/n)), inradius r = s ÷ (2 tan(180°/n)), interior angle = 180° × (n − 2) ÷ n, beam mitre from square = 180° ÷ n, area = n·s·r ÷ 2, chord between corners i apart = 2R sin(i × 180°/n). Corner coordinates are measured from the centre peg. Check the diagonals on site against the table before fixing anything.",
inputs="""
      <div class="row">
        <label for="N">Number of sides<input id="N" type="number" step="1" value="8"></label>
        <label for="BY">Size given as
          <select id="BY">
            <option value="s" selected>Side length</option>
            <option value="R">Radius to corner</option>
            <option value="F">Across flats (odd: corner to flat)</option>
            <option value="C">Across corners (odd: longest diagonal)</option>
          </select>
        </label>
      </div>
      <div class="row">
        <label for="V">Size m<input id="V" type="number" step="0.05" value="3"></label>
        <label for="RO">Rotate first corner °<input id="RO" type="number" step="0.5" value="0"></label>
      </div>
      <div class="row">
        <label for="PO">Post size mm<input id="PO" type="number" step="10" value="150"></label>
        <label for="RH">Roof rise to apex m<input id="RH" type="number" step="0.05" value="1.2"></label>
      </div>
      <p class="note">Radius = side is true only for a hexagon. Drive a centre peg, set the first corner on the radius at the rotate angle (0° = straight up the page, clockwise), then swing the side length from corner to corner and check the diagonals. The roof rise gives the hip rafter for a pointed (pyramid) roof over the corners.</p>
""",
right="""
      <div class="readout">
        <div><b>Radius to corner</b><span id="oR" class="hi">–</span></div>
        <div><b>Side</b><span id="oS">–</span></div>
        <div><b>Beam mitre</b><span id="oM">–</span></div>
        <div><b>Area</b><span id="oA">–</span></div>
      </div>
      <div class="views">
        <div class="view full"><h2>Setting-out plan <span id="plL"></span></h2><svg id="pl" viewBox="0 0 600 420" role="img" aria-label="Plan of the polygon with centre, radius, flats and corner numbers"></svg></div>
        <div class="view"><h2>Beam corner joint <span id="jtL"></span></h2><svg id="jt" viewBox="0 0 420 260" role="img" aria-label="Detail of two edge beams meeting at a corner with the mitre angle"></svg></div>
        <div class="view"><h2>Roof section on a hip <span id="rsL"></span></h2><svg id="rs" viewBox="0 0 420 260" role="img" aria-label="Section along a hip rafter from corner to apex"></svg></div>
      </div>
      <div class="data"><h2>Corner coordinates from the centre peg <span id="dtL"></span></h2><div class="tablewrap"><table><thead><tr><th>Corner</th><th>Bearing</th><th>x (east)</th><th>y (north)</th><th>To next</th></tr></thead><tbody id="tb"></tbody></table></div></div>
      <div class="data"><h2>Diagonal checks <span id="dgL"></span></h2><div class="tablewrap"><table><thead><tr><th>Corner to corner</th><th>Chord</th><th>How many</th></tr></thead><tbody id="tb2"></tbody></table></div></div>
""",
css=".view.full svg{max-height:440px}",
js=r"""
const num=(id,min,max,def)=>{const v=parseFloat($(id).value);return Number.isFinite(v)?Math.min(max,Math.max(min,v)):def};
const D=Math.PI/180;
function calc(){
  const p={n:Math.round(num("N",3,24,8)),by:$("BY").value,v:num("V",0.1,200,3),ro:num("RO",-360,360,0),po:num("PO",0,1000,150),rh:num("RH",0,50,1.2)};
  const a=Math.PI/p.n;
  const kL=Math.floor(p.n/2),ev=p.n%2===0;
  if(p.by==="R")p.s=2*p.v*Math.sin(a);
  else if(p.by==="C")p.s=2*(ev?p.v/2:p.v/(2*Math.sin(kL*a)))*Math.sin(a);
  else if(p.by==="F")p.s=ev?p.v*Math.tan(a):2*(p.v/(1+Math.cos(a)))*Math.sin(a);
  else p.s=p.v;
  p.R=p.s/(2*Math.sin(a));p.r=p.s/(2*Math.tan(a));
  p.acrossC=ev?2*p.R:2*p.R*Math.sin(kL*a);p.acrossF=ev?2*p.r:p.R+p.r;
  p.int=180*(p.n-2)/p.n;p.mitre=180/p.n;p.area=p.n*p.s*p.r/2;p.per=p.n*p.s;
  p.pts=[];for(let i=0;i<p.n;i++){const b=p.ro+i*360/p.n;p.pts.push({i:i+1,b:((b%360)+360)%360,x:p.R*Math.sin(b*D),y:p.R*Math.cos(b*D)})}
  p.chords=[];for(let k=1;k<=Math.floor(p.n/2);k++)p.chords.push({k,len:2*p.R*Math.sin(k*a),cnt:(p.n%2===0&&k===p.n/2)?p.n/2:p.n});
  p.hip=Math.hypot(p.R,p.rh);p.hipP=Math.atan2(p.rh,p.R)/D;p.comm=Math.hypot(p.r,p.rh);p.faceP=Math.atan2(p.rh,p.r)/D;
  return p;
}
function render(){
  const p=calc(),ink=css("--ink"),ink2=css("--ink-2"),red=css("--red"),blue=css("--blue"),sun=css("--sun"),ok=css("--ok");
  const M="IBM Plex Mono, monospace";
  $("oR").textContent=fmt(p.R,3)+" m";$("oS").textContent=fmt(p.s,3)+" m";$("oM").textContent=fmt(p.mitre,2)+"°";$("oA").textContent=fmt(p.area,2)+" m²";
  // plan
  const sv=$("pl");sv.innerHTML="";const sc=150/p.R,cx=300,cy=215,X=x=>cx+x*sc,Y=y=>cy-y*sc;
  el("circle",{cx,cy,r:p.R*sc,fill:"none",stroke:ink2,"stroke-dasharray":"4 6"},sv);
  el("circle",{cx,cy,r:p.r*sc,fill:"none",stroke:blue,"stroke-dasharray":"2 5"},sv);
  el("polygon",{points:p.pts.map(q=>`${X(q.x)},${Y(q.y)}`).join(" "),fill:sun,"fill-opacity":.18,stroke:ink,"stroke-width":2.5},sv);
  const ps=Math.max(3,p.po/1000*sc);
  p.pts.forEach(q=>{el("rect",{x:X(q.x)-ps/2,y:Y(q.y)-ps/2,width:ps,height:ps,fill:ink},sv);
    const lx=X(q.x*1.13),ly=Y(q.y*1.13);el("text",{x:lx,y:ly+5,"text-anchor":"middle",fill:ink,"font-size":13,"font-family":M},sv,`${q.i}`)});
  const q0=p.pts[0];el("line",{x1:cx,y1:cy,x2:X(q0.x),y2:Y(q0.y),stroke:red,"stroke-width":3},sv);
  const mb=(p.ro+180/p.n)*D;el("line",{x1:cx,y1:cy,x2:cx+p.r*sc*Math.sin(mb),y2:cy-p.r*sc*Math.cos(mb),stroke:blue,"stroke-width":2},sv);
  el("circle",{cx,cy,r:4,fill:red},sv);
  el("text",{x:16,y:24,fill:red,"font-size":14,"font-family":M},sv,`R = ${fmt(p.R,3)} m to each corner`);
  el("text",{x:16,y:44,fill:blue,"font-size":14,"font-family":M},sv,`r = ${fmt(p.r,3)} m to each flat`);
  el("text",{x:584,y:24,"text-anchor":"end",fill:ink,"font-size":14,"font-family":M},sv,`side ${fmt(p.s,3)} m × ${p.n}`);
  el("text",{x:584,y:44,"text-anchor":"end",fill:ink2,"font-size":13,"font-family":M},sv,`interior ${fmt(p.int,2)}°`);
  el("text",{x:16,y:404,fill:ink2,"font-size":13,"font-family":M},sv,`${p.n%2?"longest diagonal":"across corners"} ${fmt(p.acrossC,3)} m`);
  el("text",{x:584,y:404,"text-anchor":"end",fill:ink2,"font-size":13,"font-family":M},sv,`${p.n%2?"corner to flat":"across flats"} ${fmt(p.acrossF,3)} m`);
  $("plL").textContent=`${p.n} sides · perimeter ${fmt(p.per,2)} m`;
  // joint
  const s2=$("jt");s2.innerHTML="";const jx=210,jy=80,L=150,bw=26,ext=180-p.int;// beams meet at corner, each turned by mitre
  const ang1=(180+ext/2)*D,ang2=(-ext/2)*D;
  // draw outer edges simply as two strips
  const strip=(ang,sgn)=>{const dx=Math.cos(ang),dy=-Math.sin(ang),nx=-dy*sgn,ny=dx*sgn,t=Math.tan(p.mitre*D)*bw;
    el("polygon",{points:`${jx},${jy} ${jx+dx*L},${jy+dy*L} ${jx+dx*L+nx*bw},${jy+dy*L+ny*bw} ${jx+nx*bw+dx*t},${jy+ny*bw+dy*t}`,fill:sun,"fill-opacity":.35,stroke:ink,"stroke-width":1.5},s2)};
  strip(ang1,-1);strip(ang2,1);
  el("line",{x1:jx,y1:jy-6,x2:jx,y2:jy+bw/Math.cos(p.mitre*D)+8,stroke:red,"stroke-width":2},s2);
  el("text",{x:210,y:24,"text-anchor":"middle",fill:red,"font-size":14,"font-family":M},s2,`cut each beam ${fmt(p.mitre,2)}° off square`);
  el("text",{x:210,y:44,"text-anchor":"middle",fill:ink2,"font-size":13,"font-family":M},s2,`beams turn ${fmt(ext,2)}° at each corner`);
  el("text",{x:210,y:248,"text-anchor":"middle",fill:ink2,"font-size":13,"font-family":M},s2,`interior angle ${fmt(p.int,2)}°`);
  $("jtL").textContent=`mitre ${fmt(p.mitre,1)}°`;
  // roof section
  const s3=$("rs");s3.innerHTML="";const k3=Math.min(300/p.R,150/Math.max(p.rh,0.05)),bx=60,by=210;
  el("polygon",{points:`${bx},${by} ${bx+p.R*k3},${by} ${bx+p.R*k3},${by-p.rh*k3}`,fill:sun,"fill-opacity":.18,stroke:ink2},s3);
  el("line",{x1:bx,y1:by,x2:bx+p.R*k3,y2:by-p.rh*k3,stroke:red,"stroke-width":3},s3);
  el("text",{x:bx+p.R*k3/2,y:by+20,"text-anchor":"middle",fill:ink,"font-size":13,"font-family":M},s3,`R ${fmt(p.R,2)} m`);
  el("text",{x:bx+p.R*k3+6,y:by-p.rh*k3/2,fill:ink,"font-size":13,"font-family":M},s3,`${fmt(p.rh,2)}`);
  el("text",{x:20,y:26,fill:red,"font-size":13,"font-family":M},s3,`hip ${fmt(p.hip,3)} m at ${fmt(p.hipP,1)}°`);
  el("text",{x:20,y:46,fill:ink2,"font-size":13,"font-family":M},s3,`face ${fmt(p.comm,3)} m at ${fmt(p.faceP,1)}°`);
  $("rsL").textContent=p.rh>0?`${p.n} hips`:"flat roof";
  // tables
  $("tb").innerHTML=p.pts.map(q=>`<tr><td>${q.i}</td><td>${fmt(q.b,2)}°</td><td>${fmt(Math.abs(q.x)<5e-7?0:q.x,3)}</td><td>${fmt(Math.abs(q.y)<5e-7?0:q.y,3)}</td><td>${fmt(p.s,3)}</td></tr>`).join("");
  $("dtL").textContent=`m, bearing clockwise from up`;
  $("tb2").innerHTML=p.chords.map(c=>`<tr><td>${c.k===1?"next corner (side)":`${c.k} corners apart`}</td><td>${fmt(c.len,3)} m</td><td>${c.cnt}</td></tr>`).join("");
  $("dgL").textContent=`tape these to check`;
}
""")
