APP = dict(
slug="footing-volume", title="Sloped Footing Volume", h1="Sloped Footing Volume",
sub="Enter an isolated sloped (trapezoidal) footing: base, top, depths and how many. Get the exact concrete volume by the prismoidal formula, the error of the average-of-ends shortcut, and cement, sand and aggregate for the mix.",
meta=[("Sheet","T-60"),("Method","Prismoidal formula"),("Units","m, m³, bags"),("By","@smart_tools_every_week")],
source="Sloped part (a frustum between two parallel rectangles L×B and a×b, height h): V = h ÷ 6 × (A1 + A2 + 4·Am), with Am = the mid-height section ((L+a)/2 × (B+b)/2); exact for this solid (prismoidal formula, any mensuration or estimating text). The average-of-ends shortcut h × (A1 + A2) ÷ 2 always overestimates it. Materials: dry volume = wet volume × the dry factor (1.54 is the usual estimating figure for nominal mixes), cement 1440 kg/m³, 50 kg bags. The factor, wastage and mix are editable; follow your specification and the structural drawings.",
inputs="""
      <div class="row">
        <label for="L">Base length L m<input id="L" type="number" step="0.05" value="2"></label>
        <label for="B">Base width B m<input id="B" type="number" step="0.05" value="2"></label>
      </div>
      <div class="row">
        <label for="A">Top length a m<input id="A" type="number" step="0.05" value="0.5"></label>
        <label for="BT">Top width b m<input id="BT" type="number" step="0.05" value="0.5"></label>
      </div>
      <div class="row">
        <label for="D1">Edge depth (block) m<input id="D1" type="number" step="0.05" value="0.3"></label>
        <label for="D2">Sloped height h m<input id="D2" type="number" step="0.05" value="0.45"></label>
      </div>
      <div class="row">
        <label for="N">Number of footings<input id="N" type="number" step="1" value="12"></label>
        <label for="PC">PCC bed under, mm (0 = none)<input id="PC" type="number" step="25" value="100"></label>
      </div>
      <label for="MX">Mix (cement : sand : aggregate)
        <select id="MX">
          <option value="1,1,2">M25 nominal 1 : 1 : 2</option>
          <option value="1,1.5,3" selected>M20 nominal 1 : 1.5 : 3</option>
          <option value="1,2,4">M15 nominal 1 : 2 : 4</option>
          <option value="1,4,8">PCC 1 : 4 : 8</option>
        </select>
      </label>
      <div class="row">
        <label for="DF">Dry volume factor<input id="DF" type="number" step="0.01" value="1.54"></label>
        <label for="WS">Wastage %<input id="WS" type="number" step="1" value="2"></label>
      </div>
      <p class="note">The top a × b is usually the column plus a 50 to 75 mm offset on each side. The PCC bed projects 150 mm past the base on every side and is mixed 1 : 4 : 8. Design mixes (M25 and above) are batched by weight from a mix design: use those quantities instead of this nominal mix.</p>
""",
right="""
      <div class="readout">
        <div><b>One footing</b><span id="oV" class="hi">–</span></div>
        <div><b>Sloped part</b><span id="oS">–</span></div>
        <div><b>All footings</b><span id="oT">–</span></div>
        <div><b>Cement</b><span id="oC">–</span></div>
      </div>
      <div class="views">
        <div class="view full"><h2>Footing, 3D and section <span id="isL"></span></h2><svg id="is" viewBox="0 0 600 380" role="img" aria-label="Isometric view and section of the sloped footing"></svg></div>
        <div class="view"><h2>Plan <span id="plL"></span></h2><svg id="pl" viewBox="0 0 420 260" role="img" aria-label="Plan of the footing base and top"></svg></div>
        <div class="view"><h2>Shortcut vs exact <span id="cmL"></span></h2><svg id="cm" viewBox="0 0 420 260" role="img" aria-label="Bars comparing average-of-ends and prismoidal volumes"></svg></div>
      </div>
      <div class="data"><h2>Volume, one footing <span id="dtL"></span></h2><div class="tablewrap"><table><thead><tr><th>Part</th><th>Formula</th><th>m³</th></tr></thead><tbody id="tb"></tbody></table></div></div>
      <div class="data"><h2>Materials for all footings <span id="mtL"></span></h2><div class="tablewrap"><table><thead><tr><th>Item</th><th>Footing concrete</th><th>PCC bed</th><th>Total</th></tr></thead><tbody id="tb2"></tbody></table></div></div>
""",
css=".view.full svg{max-height:400px}",
js=r"""
const num=(id,min,max,def)=>{const v=parseFloat($(id).value);return Number.isFinite(v)?Math.min(max,Math.max(min,v)):def};
function calc(){
  const p={L:num("L",0.2,20,2),B:num("B",0.2,20,2),d1:num("D1",0,3,0.3),h:num("D2",0,3,0.45),n:Math.round(num("N",1,999,12)),pc:num("PC",0,500,100),df:num("DF",1,2,1.54),ws:num("WS",0,25,2)};
  p.a=Math.min(num("A",0.05,20,0.5),p.L);p.b=Math.min(num("BT",0.05,20,0.5),p.B);
  p.mix=$("MX").value.split(",").map(Number);
  p.A1=p.L*p.B;p.A2=p.a*p.b;p.Am=(p.L+p.a)/2*(p.B+p.b)/2;
  p.blk=p.A1*p.d1;p.slope=p.h/6*(p.A1+p.A2+4*p.Am);p.avg=p.h*(p.A1+p.A2)/2;p.fr=p.h/3*(p.A1+p.A2+Math.sqrt(p.A1*p.A2));
  p.one=p.blk+p.slope;p.oneAvg=p.blk+p.avg;p.err=p.slope>0?(p.avg/p.slope-1)*100:0;
  p.all=p.one*p.n;p.pcc=(p.L+0.3)*(p.B+0.3)*p.pc/1000*p.n;
  const mat=(V,mx)=>{const dry=V*p.df*(1+p.ws/100),s=mx[0]+mx[1]+mx[2],c=dry*mx[0]/s;return {dry,c,bags:c*1440/50,sand:dry*mx[1]/s,agg:dry*mx[2]/s}};
  p.mF=mat(p.all,p.mix);p.mP=mat(p.pcc,[1,4,8]);
  p.height=p.d1+p.h;
  return p;
}
function render(){
  const p=calc(),ink=css("--ink"),ink2=css("--ink-2"),red=css("--red"),blue=css("--blue"),sun=css("--sun"),ok=css("--ok");
  const M="IBM Plex Mono, monospace",CON="#9AA5AE";
  $("oV").textContent=fmt(p.one,3)+" m³";$("oS").textContent=fmt(p.slope,3)+" m³";$("oT").textContent=fmt(p.all,2)+" m³";$("oC").textContent=Math.ceil(p.mF.bags+p.mP.bags-1e-9)+" bags";
  // isometric (left) + section (right)
  const sv=$("is");sv.innerHTML="";const big=Math.max(p.L,p.B,p.height*1.6),k=150/big,c30=Math.cos(Math.PI/6),s30=.5,ox=170,oy=190;
  const P=(x,y,z)=>[ox+(x-y)*c30*k,oy+(x+y)*s30*k-z*k];
  const poly=(pts,fill,op)=>el("polygon",{points:pts.map(q=>P(...q).join(",")).join(" "),fill,"fill-opacity":op,stroke:ink,"stroke-width":1.5,"stroke-linejoin":"round"},sv);
  const cx=p.L/2,cy=p.B/2,ax=p.a/2,by=p.b/2,z1=p.d1,z2=p.d1+p.h;
  // PCC
  if(p.pc>0){const e=0.15,t=p.pc/1000;poly([[-e,-e,0],[p.L+e,-e,0],[p.L+e,p.B+e,0],[-e,p.B+e,0]],CON,.15);poly([[-e,p.B+e,-t],[p.L+e,p.B+e,-t],[p.L+e,p.B+e,0],[-e,p.B+e,0]],CON,.25);poly([[p.L+e,-e,-t],[p.L+e,p.B+e,-t],[p.L+e,p.B+e,0],[p.L+e,-e,0]],CON,.18)}
  // block faces (front two)
  poly([[0,p.B,0],[p.L,p.B,0],[p.L,p.B,z1],[0,p.B,z1]],CON,.55);poly([[p.L,0,0],[p.L,p.B,0],[p.L,p.B,z1],[p.L,0,z1]],CON,.4);
  // sloped faces
  const t1=[cx-ax,cy-by,z2],t2=[cx+ax,cy-by,z2],t3=[cx+ax,cy+by,z2],t4=[cx-ax,cy+by,z2];
  poly([[0,0,z1],[p.L,0,z1],t2,t1],CON,.3);poly([[0,0,z1],t1,t4,[0,p.B,z1]],CON,.35);
  poly([[0,p.B,z1],[p.L,p.B,z1],t3,t4],sun,.4);poly([[p.L,0,z1],[p.L,p.B,z1],t3,t2],sun,.28);
  poly([t1,t2,t3,t4],CON,.7);
  // column stub
  const cs=Math.max(0.05,Math.min(ax,by)*0.7);poly([[cx-cs,cy+cs,z2],[cx+cs,cy+cs,z2],[cx+cs,cy+cs,z2+0.35*big/2],[cx-cs,cy+cs,z2+0.35*big/2]],blue,.35);poly([[cx+cs,cy-cs,z2],[cx+cs,cy+cs,z2],[cx+cs,cy+cs,z2+0.35*big/2],[cx+cs,cy-cs,z2+0.35*big/2]],blue,.25);
  el("text",{x:16,y:24,fill:ink,"font-size":14,"font-family":M},sv,`${fmt(p.L,2)} × ${fmt(p.B,2)} m base`);
  el("text",{x:16,y:44,fill:ink2,"font-size":13,"font-family":M},sv,`top ${fmt(p.a,2)} × ${fmt(p.b,2)} m`);
  // section on right
  const kx=Math.min(220/p.L,200/Math.max(p.height,0.1)),sx=470,sy=300,hw=p.L/2*kx,ta=p.a/2*kx;
  el("polygon",{points:`${sx-hw},${sy} ${sx+hw},${sy} ${sx+hw},${sy-p.d1*kx} ${sx+ta},${sy-p.height*kx} ${sx-ta},${sy-p.height*kx} ${sx-hw},${sy-p.d1*kx}`,fill:CON,"fill-opacity":.4,stroke:ink,"stroke-width":2},sv);
  if(p.h>0)el("line",{x1:sx-hw,y1:sy-p.d1*kx,x2:sx+hw,y2:sy-p.d1*kx,stroke:ink2,"stroke-dasharray":"4 4"},sv);
  const mh=sy-(p.d1+p.h/2)*kx,mw=(p.L+p.a)/4*kx;if(p.h>0)el("line",{x1:sx-mw,y1:mh,x2:sx+mw,y2:mh,stroke:red,"stroke-width":2,"stroke-dasharray":"6 4"},sv);
  el("text",{x:sx,y:sy+22,"text-anchor":"middle",fill:ink,"font-size":13,"font-family":M},sv,`L ${fmt(p.L,2)}`);
  el("text",{x:sx,y:sy-p.height*kx-10,"text-anchor":"middle",fill:ink,"font-size":13,"font-family":M},sv,`a ${fmt(p.a,2)}`);
  el("text",{x:584,y:24,"text-anchor":"end",fill:red,"font-size":13,"font-family":M},sv,`- - mid-section Am ${fmt(p.Am,3)} m²`);
  el("text",{x:584,y:44,"text-anchor":"end",fill:ink2,"font-size":13,"font-family":M},sv,`h ${fmt(p.h,2)} + edge ${fmt(p.d1,2)} m`);
  el("text",{x:16,y:368,fill:ink2,"font-size":13,"font-family":M},sv,`${p.n} footings · ${fmt(p.all,2)} m³ concrete`);
  $("isL").textContent=`${fmt(p.one,3)} m³ each`;
  // plan
  const s2=$("pl");s2.innerHTML="";const kp=Math.min(300/p.L,200/p.B),px=210,py=125;
  if(p.pc>0)el("rect",{x:px-(p.L/2+.15)*kp,y:py-(p.B/2+.15)*kp,width:(p.L+.3)*kp,height:(p.B+.3)*kp,fill:"none",stroke:ink2,"stroke-dasharray":"3 4"},s2);
  el("rect",{x:px-p.L/2*kp,y:py-p.B/2*kp,width:p.L*kp,height:p.B*kp,fill:CON,"fill-opacity":.3,stroke:ink,"stroke-width":2},s2);
  [[-1,-1],[1,-1],[1,1],[-1,1]].forEach(([i,j])=>el("line",{x1:px+i*p.L/2*kp,y1:py+j*p.B/2*kp,x2:px+i*p.a/2*kp,y2:py+j*p.b/2*kp,stroke:ink2},s2));
  el("rect",{x:px-p.a/2*kp,y:py-p.b/2*kp,width:p.a*kp,height:p.b*kp,fill:CON,"fill-opacity":.7,stroke:ink,"stroke-width":1.5},s2);
  el("text",{x:210,y:252,"text-anchor":"middle",fill:ink2,"font-size":13,"font-family":M},s2,`A1 ${fmt(p.A1,3)} · A2 ${fmt(p.A2,3)} m²`);
  $("plL").textContent=p.pc>0?`PCC ${Math.round(p.pc)} mm dashed`:"no PCC bed";
  // compare bars
  const s3=$("cm");s3.innerHTML="";const mx=Math.max(p.avg,p.slope,1e-6),bw=300;
  [["average of ends",p.avg,red,70],["prismoidal (exact)",p.slope,ok,150]].forEach(([n,v,c,y])=>{el("rect",{x:40,y,width:Math.max(1,v/mx*bw),height:36,fill:c,"fill-opacity":.6},s3);
    el("text",{x:40,y:y-8,fill:ink,"font-size":13,"font-family":M},s3,`${n}: ${fmt(v,3)} m³`)});
  el("text",{x:40,y:236,fill:p.err>0.05?red:ink2,"font-size":13,"font-family":M},s3,`shortcut +${fmt(p.err,1)}% on the sloped part`);
  $("cmL").textContent=`+${fmt((p.avg-p.slope)*p.n,2)} m³ over ${p.n}`;
  // tables
  const rows=[["Rectangular block","L × B × edge depth",p.blk],["Sloped part","h/6 × (A1 + A2 + 4Am)",p.slope],["One footing","block + sloped",p.one],["Shortcut sloped part","h × (A1 + A2) ÷ 2",p.avg],["Pyramid frustum check","h/3 × (A1 + A2 + √(A1·A2))",p.fr]];
  $("tb").innerHTML=rows.map((r,i)=>`<tr><td>${r[0]}</td><td>${r[1]}</td><td class="${i===3?"bad":i===2?"ok":""}">${fmt(r[2],4)}</td></tr>`).join("");
  $("dtL").textContent=Math.abs(p.fr-p.slope)<1e-6?"frustum = prismoidal (similar ends)":"ends not similar: frustum formula is off";
  const F=p.mF,Q=p.mP,tr=(n,a,b,d)=>`<tr><td>${n}</td><td>${fmt(a,d)}</td><td>${fmt(b,d)}</td><td>${fmt(a+b,d)}</td></tr>`;
  $("tb2").innerHTML=tr("Wet concrete m³",p.all,p.pcc,2)+tr("Dry volume m³",F.dry,Q.dry,2)+tr("Cement bags (50 kg)",F.bags,Q.bags,1)+tr("Sand m³",F.sand,Q.sand,2)+tr("Aggregate m³",F.agg,Q.agg,2);
  $("mtL").textContent=`${p.mix.join(" : ")} · factor ${fmt(p.df,2)} · +${fmt(p.ws,0)}%`;
}
""")
