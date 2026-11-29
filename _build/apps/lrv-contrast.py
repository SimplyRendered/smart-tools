def surf(k, label, hexv):
    return f"""
      <div class="srow"><label for="C{k}">{label}<input id="C{k}" type="color" value="{hexv}"></label><label for="N{k}">Measured LRV<input id="N{k}" type="number" step="1" placeholder="auto"></label></div>"""
APP = dict(
slug="lrv-contrast", title="Colour Contrast (LRV) Checker", h1="Colour Contrast (LRV)",
sub="Pick wall, floor, door, frame, handle and switch colours. It estimates each Light Reflectance Value, checks the contrast between them and shows the room with the colour taken away.",
meta=[("Sheet","T-69"),("Method","LRV difference"),("Units","LRV points"),("By","@smart_tools_every_week")],
source="LRV estimated from the screen colour as 100 × relative luminance, Y = 0.2126 R + 0.7152 G + 0.0722 B with linearised sRGB (W3C WCAG 2.1). Screen colours are approximate: use the paint or laminate maker's measured LRV to specify. Harmonised Guidelines and Standards for Universal Accessibility in India 2021: 30 points between flooring, walls and fixtures in toilets (3.13.2); door contrasting with frame or wall (4.10.1), handle with door (4.10.9), switch plate with wall (4.9.10), architrave with wall (4.4.7). UK Approved Document M Vol. 2 uses 30 points (20 above 200 lux; 15 for projecting door furniture). Where a clause says only 'contrast', the points used here are a design target you can edit, not a legal limit.",
inputs="""
      <label for="DS">Door lighter / darker<input id="DS" type="range" min="-100" max="100" step="1" value="0"></label>""" + surf("w","Wall","#8fa98f") + surf("d","Door","#c98a6b") + surf("f","Floor","#b9b2a6") + surf("a","Door frame","#f4f2ec") + surf("h","Handle","#9a9da0") + surf("s","Switch plate","#f2f2f2") + """
      <div class="row">
        <label for="TG">Surfaces need<input id="TG" type="number" step="1" value="30"></label>
        <label for="TH">Handle needs<input id="TH" type="number" step="1" value="15"></label>
      </div>
      <p class="note">Leave 'Measured LRV' empty to estimate it from the colour. A measured value replaces the estimate (the drawing keeps your colour; a measured door value ignores the slider).</p>
""",
right="""
      <div class="readout">
        <div><b>Wall LRV</b><span id="oW">–</span></div>
        <div><b>Door LRV</b><span id="oD">–</span></div>
        <div><b>Door vs wall</b><span id="oX" class="hi">–</span></div>
        <div><b>Checks passed</b><span id="oP">–</span></div>
      </div>
      <div class="views">
        <div class="view full"><h2>In colour, then without it <span id="vL"></span></h2><svg id="sv" viewBox="0 0 600 340" role="img" aria-label="Room elevation in colour and in greyscale"></svg></div>
      </div>
      <div class="data"><h2>Every pair <span id="dtL">LRV points</span></h2><div class="tablewrap"><table><thead><tr><th>Pair</th><th>LRVs</th><th>Difference</th><th>Target</th><th>Result</th></tr></thead><tbody id="tb"></tbody></table></div></div>
      <div class="data" style="border-top:1.5px solid var(--ink)"><h2>Common finishes against this wall <span>estimates</span></h2><div class="tablewrap"><table><thead><tr><th>Colour</th><th>LRV</th><th>Difference</th><th>Result</th></tr></thead><tbody id="t2"></tbody></table></div></div>
""",
css=""".srow{display:grid;grid-template-columns:1fr 1fr;gap:10px}input[type=color]{height:36px;padding:3px}.view.full svg{max-height:440px}
.sw{display:inline-block;width:12px;height:12px;margin-right:6px;border:1px solid var(--ink-2);vertical-align:-1px}""",
js=r"""
const rgb=h=>{const m=/^#?([0-9a-f]{6})$/i.exec(h||"");const n=m?parseInt(m[1],16):0;return [n>>16&255,n>>8&255,n&255]};
const hex=c=>"#"+c.map(v=>Math.round(Math.min(255,Math.max(0,v))).toString(16).padStart(2,"0")).join("");
const lin=v=>{v/=255;return v<=0.04045?v/12.92:Math.pow((v+0.055)/1.055,2.4)};
const lrvOf=h=>{const [r,g,b]=rgb(h);return 100*(0.2126*lin(r)+0.7152*lin(g)+0.0722*lin(b))};
const grey=l=>{const y=Math.min(1,Math.max(0,l/100));const v=255*(y<=0.0031308?12.92*y:1.055*Math.pow(y,1/2.4)-0.055);return hex([v,v,v])};
const mix=(h,t)=>hex(rgb(h).map(v=>t>=0?v+(255-v)*t:v*(1+t)));
const num=(id,min,max,def)=>{const v=parseFloat($(id).value);return Number.isFinite(v)?Math.min(max,Math.max(min,v)):def};
function calc(){
  const S={};
  for(const k of ["w","d","f","a","h","s"]){let c=$("C"+k).value;const m=parseFloat($("N"+k).value);
    const meas=Number.isFinite(m);if(k==="d"&&!meas)c=mix(c,num("DS",-100,100,0)/100);
    S[k]={c,l:meas?Math.min(100,Math.max(0,m)):lrvOf(c),meas}}
  const T=num("TG",0,100,30),TH=num("TH",0,100,15);
  const pairs=[["Door vs wall","d","w",T],["Wall vs floor","w","f",T],["Frame vs wall","a","w",T],["Handle vs door","h","d",TH],["Switch vs wall","s","w",T]]
    .map(([n,a,b,need])=>{const d=Math.abs(Math.round(S[a].l)-Math.round(S[b].l));return {n,a,b,need,d,ok:d>=need}});
  return {S,T,TH,pairs,passed:pairs.filter(p=>p.ok).length};
}
function render(){
  const r=calc(),S=r.S,ink=css("--ink"),ink2=css("--ink-2"),M="IBM Plex Mono, monospace";
  const dw=r.pairs[0];
  $("oW").textContent=Math.round(S.w.l);$("oD").textContent=Math.round(S.d.l);
  $("oX").textContent=dw.d+" pts";$("oX").className=dw.ok?"ok":"bad";
  $("oP").textContent=r.passed+" of "+r.pairs.length;
  const s=$("sv");s.innerHTML="";
  const scene=(ox,col,title)=>{
    el("text",{x:ox,y:16,fill:ink,"font-size":15,"font-family":M},s,title);
    el("rect",{x:ox,y:24,width:290,height:220,fill:col("w")},s);
    el("rect",{x:ox,y:244,width:290,height:56,fill:col("f")},s);
    el("rect",{x:ox+54,y:60,width:116,height:184,fill:col("a")},s);
    el("rect",{x:ox+64,y:70,width:96,height:174,fill:col("d")},s);
    el("rect",{x:ox+132,y:156,width:22,height:7,rx:3,fill:col("h")},s);
    el("circle",{cx:ox+151,cy:159.5,r:6,fill:col("h")},s);
    el("rect",{x:ox+210,y:132,width:40,height:30,rx:2,fill:col("s")},s);
    el("rect",{x:ox+218,y:139,width:10,height:16,fill:col("s"),stroke:"#777","stroke-width":1},s);
    el("rect",{x:ox,y:24,width:290,height:276,fill:"none",stroke:ink2},s);
  };
  scene(5,k=>S[k].c,"As you see it");
  scene(305,k=>grey(S[k].l),"Colour removed");
  el("text",{x:300,y:328,"text-anchor":"middle",fill:dw.ok?"#3FA66B":"#E0533A","font-size":15,"font-weight":600,"font-family":M},s,`door ${Math.round(S.d.l)} vs wall ${Math.round(S.w.l)}: ${dw.d} points, ${dw.ok?"passes":"fails"} ${+r.T.toFixed(0)}`);
  $("vL").textContent="door "+S.d.c;
  $("tb").innerHTML=r.pairs.map(p=>`<tr><td>${p.n}</td><td>${Math.round(S[p.a].l)} / ${Math.round(S[p.b].l)}</td><td>${p.d}</td><td>${+p.need.toFixed(0)}</td><td class="${p.ok?'ok':'bad'}">${p.ok?"Pass":"Fail"}</td></tr>`).join("");
  const lib=[["Off white","#f4f2ec"],["Cream","#efe3c2"],["Light grey","#c9cccd"],["Teak","#9a6a3a"],["Mid grey","#7f8487"],["Walnut","#5b3e2b"],["Navy","#1f2f55"],["Charcoal","#33373a"]];
  $("t2").innerHTML=lib.map(([n,c])=>{const l=lrvOf(c),d=Math.abs(Math.round(l)-Math.round(S.w.l)),ok=d>=r.T;return `<tr><td><span class="sw" style="background:${c}"></span>${n}</td><td>${Math.round(l)}</td><td>${d}</td><td class="${ok?'ok':'bad'}">${ok?"Pass":"Fail"}</td></tr>`}).join("");
}
""")
