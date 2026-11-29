APP = dict(
slug="mezzanine-headroom", title="Mezzanine & Loft Headroom", h1="Mezzanine & Loft Headroom",
sub="Enter the clear height of a double-height room and the thickness of the new floor. It shows the headroom below and above the mezzanine, the range of levels that works and how much of the room you may cover, on a live section and plan.",
meta=[("Sheet","T-63"),("Method","Headroom budget"),("Units","mm"),("By","@smart_tools_every_week")],
source="Headroom below = mezzanine level − floor build-up − services drop; headroom above = total height − level − soffit drop. A level works when below ≥ minimum below and above ≥ minimum above, so the usable range is [min below + build-up + drop, total − soffit − min above]. Defaults: 2200 mm clear under a mezzanine and mezzanine area at most one third of the floor (Kerala Municipality Building Rules, mezzanine and room heights); the model building bye-laws ask 2.75 m between floors. Rules differ by city and use: edit the minimums to your local bye-law before you rely on the result.",
inputs="""
      <div class="row">
        <label for="TH">Total clear height<input id="TH" type="number" step="50" value="4800"></label>
        <label for="LV">Mezzanine level<input id="LV" type="number" step="10" value="2550"></label>
      </div>
      <div class="row">
        <label for="SL">Floor build-up<input id="SL" type="number" step="10" value="200"></label>
        <label for="DR">Drop under floor<input id="DR" type="number" step="10" value="100"></label>
      </div>
      <div class="row">
        <label for="SF">Soffit drop above<input id="SF" type="number" step="10" value="100"></label>
        <label for="PH">Person height<input id="PH" type="number" step="10" value="1750"></label>
      </div>
      <div class="row">
        <label for="MB">Min below<input id="MB" type="number" step="10" value="2200"></label>
        <label for="MA">Min above<input id="MA" type="number" step="10" value="2100"></label>
      </div>
      <div class="row">
        <label for="RL">Room length<input id="RL" type="number" step="100" value="6000"></label>
        <label for="RW">Room width<input id="RW" type="number" step="100" value="4000"></label>
      </div>
      <div class="row">
        <label for="MZ">Mezzanine depth<input id="MZ" type="number" step="100" value="1800"></label>
        <label for="CV">Max cover %<input id="CV" type="number" step="1" value="33.3"></label>
      </div>
      <p class="note">Mezzanine level is the top of the finished mezzanine floor above the finished ground floor. Floor build-up is slab plus finish. Drop under floor is beams, ducts or a false ceiling below the slab. Soffit drop above is a false ceiling or beam below the roof or upper slab.</p>
""",
right="""
      <div class="readout">
        <div><b>Headroom below</b><span id="oB">–</span></div>
        <div><b>Headroom above</b><span id="oA">–</span></div>
        <div><b>Level that works</b><span id="oR" class="hi">–</span></div>
        <div><b>Floor covered</b><span id="oC">–</span></div>
      </div>
      <div class="views">
        <div class="view full"><h2>Section <span id="seL"></span></h2><svg id="se" viewBox="0 0 600 420" role="img" aria-label="Section of the double-height room with mezzanine floor and headroom"></svg></div>
        <div class="view full"><h2>Plan <span id="plL"></span></h2><svg id="pl" viewBox="0 0 600 190" role="img" aria-label="Plan showing the mezzanine as a share of the floor"></svg></div>
      </div>
      <div class="data"><h2>Every level for this room <span id="dtL"></span></h2><div class="tablewrap"><table><thead><tr><th>Level</th><th>Below</th><th>Above</th><th>Result</th></tr></thead><tbody id="tb"></tbody></table></div></div>
""",
css=".view.full svg{max-height:430px}",
js=r"""
const num=(id,min,max,def)=>{const v=parseFloat($(id).value);return Number.isFinite(v)?Math.min(max,Math.max(min,v)):def};
function calc(){
  const p={TH:num("TH",2000,20000,4800),L:num("LV",0,20000,2550),sl:num("SL",0,1500,200),dr:num("DR",0,2000,100),sf:num("SF",0,2000,100),ph:num("PH",1000,2200,1750),
    mb:num("MB",1500,3500,2200),ma:num("MA",1500,3500,2100),rl:num("RL",1000,40000,6000),rw:num("RW",1000,40000,4000),mz:num("MZ",0,40000,1800),cv:num("CV",1,100,33.3)};
  p.mz=Math.min(p.mz,p.rl);
  p.below=p.L-p.sl-p.dr;p.above=p.TH-p.L-p.sf;
  p.okB=p.below>=p.mb;p.okA=p.above>=p.ma;
  p.lmin=p.mb+p.sl+p.dr;p.lmax=p.TH-p.sf-p.ma;p.feasible=p.lmin<=p.lmax;p.best=(p.lmin+p.lmax)/2;
  p.need=p.mb+p.sl+p.dr+p.ma+p.sf;
  p.cover=p.mz/p.rl*100;p.okC=p.cover<=p.cv+1e-9;
  return p;
}
function render(){
  const p=calc(),ink=css("--ink"),ink2=css("--ink-2"),rule=css("--rule"),M="IBM Plex Mono, monospace";
  const GOOD="#2F8A57",BAD="#E5483A",SLAB="#8A97A3";
  $("oB").textContent=Math.round(p.below)+" mm";$("oB").className=p.okB?"ok":"bad";
  $("oA").textContent=Math.round(p.above)+" mm";$("oA").className=p.okA?"ok":"bad";
  $("oR").textContent=p.feasible?Math.round(p.lmin)+"–"+Math.round(p.lmax):"none";
  $("oC").textContent=p.cover.toFixed(0)+"%";$("oC").className=p.okC?"ok":"bad";
  // section
  const se=$("se");se.innerHTML="";
  const k=Math.min(370/p.TH,470/p.rl),W=p.rl*k,Hh=p.TH*k,ox=(600-W)/2,top=26,gy=top+Hh,Y=h=>gy-h*k;
  se.setAttribute("viewBox","0 0 600 "+Math.ceil(gy+46));
  el("rect",{x:ox,y:top,width:W,height:Hh,fill:"none",stroke:ink,"stroke-width":2},se);
  el("line",{x1:ox-24,y1:gy+1,x2:ox+W+24,y2:gy+1,stroke:ink2,"stroke-width":3},se);
  el("line",{x1:ox,y1:top,x2:ox+W,y2:top,stroke:ink,"stroke-width":5},se);
  if(p.sf>0)el("rect",{x:ox,y:top+3,width:W,height:p.sf*k,fill:SLAB,"fill-opacity":.35},se);
  const mw=p.mz*k,L=p.L;
  // mezzanine
  const yTop=Y(L),yUnder=Y(L-p.sl),yDrop=Y(L-p.sl-p.dr);
  if(mw>0){
    el("rect",{x:ox,y:yTop,width:mw,height:Math.max(2,yUnder-yTop),fill:SLAB,stroke:ink,"stroke-width":1.2},se);
    if(p.dr>0)el("rect",{x:ox,y:yUnder,width:mw,height:Math.max(1,yDrop-yUnder),fill:SLAB,"fill-opacity":.35,stroke:ink2,"stroke-width":.8,"stroke-dasharray":"4 3"},se);
  }
  // people to scale
  const person=(cx,base,col)=>{const h=p.ph*k,hr=Math.max(3,h*.07);
    el("circle",{cx,cy:base-h+hr,r:hr,fill:col},se);
    el("line",{x1:cx,y1:base-h+hr*2,x2:cx,y2:base-h*0.45,stroke:col,"stroke-width":Math.max(3,h*.09),"stroke-linecap":"round"},se);
    el("line",{x1:cx,y1:base-h*0.45,x2:cx-h*.07,y2:base,stroke:col,"stroke-width":Math.max(2,h*.05),"stroke-linecap":"round"},se);
    el("line",{x1:cx,y1:base-h*0.45,x2:cx+h*.07,y2:base,stroke:col,"stroke-width":Math.max(2,h*.05),"stroke-linecap":"round"},se);};
  const px=ox+Math.max(mw*.5,Math.min(W*.5,mw*.5+20));
  person(ox+(mw>0?mw*.5:W*.15),gy,p.okB?GOOD:BAD);
  if(mw>0)person(ox+mw*.5,yTop,p.okA?GOOD:BAD);
  // dimensions
  const dx=ox+W+16;
  const dim=(y0,y1,txt,ok)=>{const h=Math.abs(y1-y0);el("line",{x1:dx,y1:y0,x2:dx,y2:y1,stroke:ok?GOOD:BAD,"stroke-width":2},se);
    el("line",{x1:dx-5,y1:y0,x2:dx+5,y2:y0,stroke:ok?GOOD:BAD,"stroke-width":2},se);el("line",{x1:dx-5,y1:y1,x2:dx+5,y2:y1,stroke:ok?GOOD:BAD,"stroke-width":2},se);
    el("text",{x:dx+9,y:(y0+y1)/2+4,fill:ok?GOOD:BAD,"font-size":13,"font-family":M},se,txt);};
  dim(gy,yDrop,Math.round(p.below),p.okB);
  dim(yTop,top+p.sf*k,Math.round(p.above),p.okA);
  el("text",{x:ox-6,y:yTop+4,"text-anchor":"end",fill:ink,"font-size":13,"font-family":M},se,"+"+Math.round(L));
  el("text",{x:300,y:gy+34,"text-anchor":"middle",fill:ink,"font-size":13,"font-family":M},se,`total ${Math.round(p.TH)} mm · min ${Math.round(p.mb)} below, ${Math.round(p.ma)} above`);
  $("seL").textContent=p.okB&&p.okA?"both floors pass":"red = too low";
  // plan
  const pl=$("pl");pl.innerHTML="";
  const k2=Math.min(420/p.rl,120/p.rw),w2=p.rl*k2,h2=p.rw*k2,x0=(600-w2)/2,y0=14;
  pl.setAttribute("viewBox","0 0 600 "+Math.ceil(y0+h2+34));
  el("rect",{x:x0,y:y0,width:w2,height:h2,fill:"none",stroke:ink,"stroke-width":2},pl);
  el("rect",{x:x0,y:y0,width:p.mz*k2,height:h2,fill:SLAB,"fill-opacity":.55,stroke:p.okC?GOOD:BAD,"stroke-width":2},pl);
  if(p.mz*k2>40)el("text",{x:x0+p.mz*k2/2,y:y0+h2/2+5,"text-anchor":"middle",fill:ink,"font-size":13,"font-family":M},pl,"mezz");
  el("text",{x:300,y:y0+h2+24,"text-anchor":"middle",fill:p.okC?GOOD:BAD,"font-size":13,"font-family":M},pl,`${p.cover.toFixed(0)}% of the floor ${p.okC?"≤":">"} ${p.cv.toFixed(0)}%`);
  $("plL").textContent=`${Math.round(p.mz)} of ${Math.round(p.rl)} mm`;
  // table
  const step=Math.max(100,Math.ceil(Math.max(0,(p.TH-3900)/100+1)/14)*100);
  let rows="";const lo=Math.round(1900/100)*100;
  let cur=null,best=1e9;
  const lv=[];for(let l=2000;l<=Math.max(2000,p.TH-1900);l+=step)lv.push(l);
  lv.forEach(l=>{const d=Math.abs(l-p.L);if(d<best){best=d;cur=l}});
  lv.forEach(l=>{const b=l-p.sl-p.dr,a=p.TH-l-p.sf,ok=b>=p.mb&&a>=p.ma;
    rows+=`<tr${l===cur?' class="now"':''}><td>${l} mm</td><td class="${b>=p.mb?'ok':'bad'}">${Math.round(b)}</td><td class="${a>=p.ma?'ok':'bad'}">${Math.round(a)}</td><td class="${ok?'ok':'bad'}">${ok?"OK":"FAIL"}</td></tr>`});
  $("tb").innerHTML=rows;
  $("dtL").textContent=p.feasible?`best level ${Math.round(p.best)} mm`:`needs ${Math.round(p.need)} mm of height`;
}
""")
