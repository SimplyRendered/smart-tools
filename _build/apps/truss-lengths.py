APP = dict(
slug="truss-lengths", title="Roof Truss Member Lengths", h1="Roof Truss Lengths",
sub="Enter the span and pitch and pick the truss. It gives the true length and angle of every rafter, tie and web, a cutting schedule and the stock lengths to order, on a live elevation.",
meta=[("Sheet","T-64"),("Method","Pythagoras on panel points"),("Units","m"),("By","@smart_tools_every_week")],
source="Geometry only (no loads): rise = ½ span × tan(pitch); panel points divide the rafter into equal parts; each member length is the straight distance between its two panel points (Pythagoras). Truss patterns: king post, W (Fink-style), Howe (diagonals rise towards the centre) and Pratt (diagonals fall towards the centre); see e.g. W. B. McKay, Building Construction Vol. 2 and any structural-analysis text for the patterns. Lengths are centre-line to centre-line between joints: add joint allowances, overhangs and cut-offs yourself, and have a structural engineer size every member.",
inputs="""
      <label for="SP">Span m (bearing to bearing)<input id="SP" type="number" step="0.5" value="8"></label>
      <label for="PT">Roof pitch degrees<input id="PT" type="number" step="1" value="25"></label>
      <label for="TY">Truss pattern
        <select id="TY">
          <option value="king">King post</option>
          <option value="fink" selected>W truss (Fink style)</option>
          <option value="howe">Howe</option>
          <option value="pratt">Pratt</option>
        </select>
      </label>
      <label for="NP">Panels per rafter (Howe, Pratt)
        <select id="NP"><option value="2">2</option><option value="3" selected>3</option><option value="4">4</option><option value="5">5</option></select>
      </label>
      <div class="row">
        <label for="NT">Trusses<input id="NT" type="number" step="1" value="6"></label>
        <label for="ST">Stock length m<input id="ST" type="number" step="0.5" value="6"></label>
      </div>
      <label for="KF">Saw kerf mm<input id="KF" type="number" step="1" value="3"></label>
      <p class="note">King post uses 2 panels per rafter and the W truss uses 3, whatever the panels box says. The rafter and tie are ordered as one piece each (continuous chords); pieces longer than the stock length are cut from full bars plus an offcut, which is where you would splice.</p>
""",
right="""
      <div class="readout">
        <div><b>Rafter</b><span id="oR" class="hi">–</span></div>
        <div><b>Rise</b><span id="oH">–</span></div>
        <div><b>Members</b><span id="oM">–</span></div>
        <div><b>Per truss</b><span id="oT">–</span></div>
      </div>
      <div class="views">
        <div class="view full"><h2>Truss elevation <span id="elL"></span></h2><svg id="ev" viewBox="0 0 600 300" role="img" aria-label="Truss elevation with every member length"></svg></div>
      </div>
      <div class="data"><h2>Cutting schedule <span id="dtL"></span></h2><div class="tablewrap"><table><thead><tr><th>Mark</th><th>Member</th><th>Length m</th><th>Angle</th><th>Qty</th><th>Total m</th></tr></thead><tbody id="tb"></tbody></table></div>
      <p class="note" id="stk" style="margin-top:10px"></p></div>
""",
css=".view.full svg{max-height:340px}",
js=r"""
const num=(id,min,max,def)=>{const v=parseFloat($(id).value);return Number.isFinite(v)?Math.min(max,Math.max(min,v)):def};
function build(L,deg,type,np){
  const a=L/2,h=a*Math.tan(deg*Math.PI/180),M=[],seen=new Set();
  const P=(x,y)=>({x,y});
  const add=(p,q,kind)=>{
    const k1=[p,q].map(o=>o.x.toFixed(4)+","+o.y.toFixed(4)).sort().join("|");
    if(seen.has(k1))return;seen.add(k1);M.push({p,q,kind});
  };
  const pair=(p,q,kind)=>{add(p,q,kind);add(P(L-p.x,p.y),P(L-q.x,q.y),kind)};
  let n=type==="king"?2:type==="fink"?3:np;
  const T=k=>P(a*k/n,h*k/n),B=k=>P(a*k/n,0);
  for(let k=0;k<n;k++)pair(T(k),T(k+1),"rafter");
  if(type==="king"){
    pair(P(0,0),B(n),"tie");pair(T(n),B(n),"web");pair(T(1),B(n),"web");
  }else if(type==="fink"){
    const b1=P(L/3,0),b2=P(2*L/3,0);
    pair(P(0,0),b1,"tie");add(b1,b2,"tie");
    pair(T(1),b1,"web");pair(T(2),b1,"web");pair(T(3),b1,"web");
  }else{
    for(let k=0;k<n;k++)pair(k?B(k):P(0,0),B(k+1),"tie");
    for(let k=1;k<=n;k++)pair(T(k),B(k),"web");
    for(let k=1;k<n;k++){ if(type==="howe")pair(B(k),T(k+1),"web");else pair(T(k),B(k+1),"web") }
  }
  return {M,a,h,n};
}
function calc(){
  const p={L:num("SP",2,30,8),deg:num("PT",5,60,25),type:["king","fink","howe","pratt"].includes($("TY").value)?$("TY").value:"fink",
    np:Math.round(num("NP",2,5,3)),nt:Math.round(num("NT",1,500,6)),st:num("ST",1,20,6),kf:num("KF",0,20,3)/1000};
  const g=build(p.L,p.deg,p.type,p.np);p.M=g.M;p.a=g.a;p.h=g.h;p.n=g.n;
  p.M.forEach(m=>{m.len=Math.hypot(m.q.x-m.p.x,m.q.y-m.p.y);m.ang=Math.atan2(Math.abs(m.q.y-m.p.y),Math.abs(m.q.x-m.p.x))*180/Math.PI});
  p.rafter=Math.hypot(p.a,p.h);
  // groups by kind + length
  const G={};p.M.forEach(m=>{const k=m.kind+"|"+m.len.toFixed(3);(G[k]=G[k]||{kind:m.kind,len:m.len,ang:m.ang,qty:0}).qty++});
  const order={rafter:0,tie:1,web:2},list=Object.values(G).sort((x,y)=>order[x.kind]-order[y.kind]||y.len-x.len);
  const pre={rafter:"R",tie:"T",web:"W"},cnt={};
  list.forEach(g2=>{cnt[g2.kind]=(cnt[g2.kind]||0)+1;g2.mark=pre[g2.kind]+cnt[g2.kind]});
  p.list=list;
  p.total=p.M.reduce((s,m)=>s+m.len,0);
  // continuous pieces: 2 rafters, 1 tie, each web
  const pieces=[p.rafter,p.rafter,p.L];p.M.filter(m=>m.kind==="web").forEach(m=>pieces.push(m.len));
  let all=[];for(let i=0;i<p.nt;i++)all.push(...pieces);
  const bars=[];let rest=[];
  all.forEach(x=>{let r=x;while(r>p.st+1e-9){bars.push({free:0,n:1});r-=p.st}rest.push(r)});
  rest.sort((x,y)=>y-x);
  const open=[];
  rest.forEach(x=>{let b=open.find(o=>o.free>=x+p.kf-1e-9);if(!b){b={free:p.st};open.push(b)}b.free-=x+p.kf});
  p.bars=bars.length+open.length;
  p.useful=all.reduce((s,x)=>s+x,0);
  p.waste=p.bars?Math.max(0,100*(1-p.useful/(p.bars*p.st))):0;
  p.splice=pieces.filter(x=>x>p.st+1e-9).length*p.nt;
  return p;
}
function render(){
  const p=calc(),ink=css("--ink"),ink2=css("--ink-2"),red=css("--red"),blue=css("--blue");
  const M="IBM Plex Mono, monospace";
  $("oR").textContent=fmt(p.rafter,2)+" m";$("oH").textContent=fmt(p.h,2)+" m";$("oM").textContent=p.M.length;$("oT").textContent=fmt(p.total,1)+" m";
  const sv=$("ev");sv.innerHTML="";
  const k=Math.min(430/p.L,190/Math.max(p.h,0.01)),ox=(600-p.L*k)/2,base=40+p.h*k;sv.setAttribute("viewBox","0 0 600 "+Math.round(base+66));
  const X=x=>ox+x*k,Y=y=>base-y*k;
  p.M.forEach(m=>{const web=m.kind==="web";
    el("line",{x1:X(m.p.x),y1:Y(m.p.y),x2:X(m.q.x),y2:Y(m.q.y),stroke:web?blue:ink,"stroke-width":web?3:5,"stroke-linecap":"round"},sv)});
  const nodes=new Map();p.M.forEach(m=>[m.p,m.q].forEach(o=>nodes.set(o.x.toFixed(3)+","+o.y.toFixed(3),o)));
  nodes.forEach(o=>el("circle",{cx:X(o.x),cy:Y(o.y),r:4,fill:css("--sheet"),stroke:red,"stroke-width":2},sv));
  // labels: one per distinct length on the left half (and the tie), when long enough
  const done=new Set();
  p.M.forEach(m=>{const mx=(m.p.x+m.q.x)/2;if(mx>p.L/2+1e-6)return;
    const key=m.kind+m.len.toFixed(2);if(done.has(key)&&m.kind!=="tie")return;done.add(key);
    const px=Math.hypot((m.q.x-m.p.x)*k,(m.q.y-m.p.y)*k);if(px<(m.kind==="web"?62:44))return;
    const ty=Y((m.p.y+m.q.y)/2),lx=X(mx)+(m.kind==="web"?9:0),ly=ty+(m.kind==="tie"?18:(m.kind==="rafter"?-12:4));
    el("text",{x:lx,y:ly,"text-anchor":m.kind==="web"?"start":"middle",fill:m.kind==="web"?blue:ink,"font-size":15,"font-family":M},sv,fmt(m.len,2));
  });
  el("line",{x1:X(0),y1:base+30,x2:X(p.L),y2:base+30,stroke:ink2,"stroke-width":1},sv);
  el("line",{x1:X(0),y1:base+24,x2:X(0),y2:base+36,stroke:ink2,"stroke-width":1},sv);
  el("line",{x1:X(p.L),y1:base+24,x2:X(p.L),y2:base+36,stroke:ink2,"stroke-width":1},sv);
  el("text",{x:300,y:base+50,"text-anchor":"middle",fill:ink,"font-size":14,"font-family":M},sv,`span ${fmt(p.L,2)} m · rise ${fmt(p.h,2)} m · pitch ${fmt(p.deg,0)}°`);
  $("elL").textContent=`${p.type==="king"?"king post":p.type==="fink"?"W truss":p.type==="howe"?"Howe, "+p.n+" panels":"Pratt, "+p.n+" panels"} · lengths in m`;
  $("tb").innerHTML=p.list.map(g=>`<tr><td>${g.mark}</td><td>${g.kind==="rafter"?"Rafter panel":g.kind==="tie"?"Tie panel":"Web"}</td><td>${fmt(g.len,3)}</td><td>${fmt(g.ang,1)}°</td><td>${g.qty}</td><td>${fmt(g.len*g.qty,2)}</td></tr>`).join("")
    +`<tr class="now"><td>All</td><td>one truss</td><td></td><td></td><td>${p.M.length}</td><td>${fmt(p.total,2)}</td></tr>`;
  $("dtL").textContent=`panel lengths, centre to centre of joints`;
  $("stk").textContent=`Order: ${p.bars} × ${fmt(p.st,1)} m stock lengths for ${p.nt} truss${p.nt>1?"es":""} (2 rafters, 1 tie and the webs each, ${fmt(p.kf*1000,0)} mm kerf), about ${fmt(p.waste,0)}% offcut.`+(p.splice?` ${p.splice} piece${p.splice>1?"s are":" is"} longer than the stock length and need splicing.`:"");
}
""")
