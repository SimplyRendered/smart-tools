APP = dict(
slug="courtyard-sun", title="Courtyard Sun Penetration", h1="Courtyard Sun Penetration",
sub="Enter the courtyard size, the wall height, your city and a date. It shows how much of the floor the sun actually reaches, hour by hour and month by month, on a live plan and section.",
meta=[("Sheet","T-62"),("Method","Solar geometry"),("Units","mm"),("By","@smart_tools_every_week")],
source="Sun position from declination δ = 23.45° · sin(360° · (284 + n) ÷ 365) and hour angle 15° per hour from solar noon: sin α = sin φ · sin δ + cos φ · cos δ · cos H (Duffie and Beckman, Solar Engineering of Thermal Processes). A floor point is sunlit when the ray to the sun clears the rim: the floor is shifted by wall height ÷ tan α along the sun's azimuth and intersected with itself. Rim walls are taken as a flat parapet, with no trees, roof overhang or louvres. Solar time, not clock time: add the longitude correction for your city.",
inputs="""
      <label for="CT">City
        <select id="CT">
          <option value="28.6" selected>Delhi 28.6° N</option>
          <option value="19.1">Mumbai 19.1° N</option>
          <option value="13.1">Chennai 13.1° N</option>
          <option value="26.9">Jaipur 26.9° N</option>
          <option value="13.0">Bengaluru 13.0° N</option>
          <option value="22.6">Kolkata 22.6° N</option>
          <option value="17.4">Hyderabad 17.4° N</option>
          <option value="23.0">Ahmedabad 23.0° N</option>
          <option value="51.5">London 51.5° N</option>
          <option value="c">Custom latitude</option>
        </select>
      </label>
      <div class="row">
        <label for="LAT">Latitude °<input id="LAT" type="number" step="0.1" value="28.6"></label>
        <label for="MO">Date (21st of)
          <select id="MO">
            <option value="21">January</option><option value="52">February</option><option value="80">March</option>
            <option value="111">April</option><option value="141">May</option><option value="172">June</option>
            <option value="202">July</option><option value="233">August</option><option value="264">September</option>
            <option value="294">October</option><option value="325">November</option><option value="355" selected>December</option>
          </select>
        </label>
      </div>
      <label for="HR">Solar time <span id="HRL" style="text-transform:none;letter-spacing:0;font-family:var(--mono)">12:00</span>
        <input id="HR" type="range" min="5" max="19" step="0.25" value="12"></label>
      <div class="row">
        <label for="LX">Width mm (across)<input id="LX" type="number" step="100" value="8000"></label>
        <label for="LY">Length mm (along)<input id="LY" type="number" step="100" value="8000"></label>
      </div>
      <div class="row">
        <label for="HT">Wall height mm<input id="HT" type="number" step="500" value="6000"></label>
        <label for="RO">Turn courtyard °<input id="RO" type="number" step="5" value="0"></label>
      </div>
      <p class="note">Wall height is measured from the courtyard floor to the top of the parapet all round. Turn courtyard: 0 means its length runs north to south; 45 means the corners point north. Times are solar time (sun due south at 12:00).</p>
""",
right="""
      <div class="readout">
        <div><b>Sun altitude</b><span id="oA">–</span></div>
        <div><b>Sun bearing</b><span id="oZ">–</span></div>
        <div><b>Floor in sun</b><span id="oS" class="hi">–</span></div>
        <div><b>Height ÷ width</b><span id="oR">–</span></div>
      </div>
      <div class="views">
        <div class="view full"><h2>Plan <span id="plL"></span></h2><svg id="pl" viewBox="0 0 600 380" role="img" aria-label="Courtyard plan with sunlit and shaded floor"></svg></div>
        <div class="view full"><h2>Section across the courtyard <span id="seL"></span></h2><svg id="se" viewBox="0 0 600 300" role="img" aria-label="Section with the sun ray over the wall"></svg></div>
      </div>
      <div class="data"><h2>This date, hour by hour <span id="dtL"></span></h2><div class="tablewrap"><table><thead><tr><th>Solar time</th><th>Altitude</th><th>Bearing</th><th>Floor in sun</th></tr></thead><tbody id="tb"></tbody></table></div></div>
      <div class="data"><h2>Every month, 9:00 to 15:00 average <span id="dt2L"></span></h2><div class="tablewrap"><table><thead><tr><th>21st of</th><th>Noon altitude</th><th>Floor in sun, avg</th><th>Floor in sun, noon</th></tr></thead><tbody id="tb2"></tbody></table></div></div>
""",
css=".view.full svg{max-height:400px}",
js=r"""
const num=(id,min,max,def)=>{const v=parseFloat($(id).value);return Number.isFinite(v)?Math.min(max,Math.max(min,v)):def};
const R=Math.PI/180,MN=["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"],DAYS=[21,52,80,111,141,172,202,233,264,294,325,355];
$("CT").addEventListener("input",()=>{const v=$("CT").value;if(v!=="c")$("LAT").value=v;render()});
function sun(lat,n,hr){
  const dec=23.45*Math.sin(R*360*(284+n)/365),Hh=15*(hr-12);
  const sa=Math.sin(lat*R)*Math.sin(dec*R)+Math.cos(lat*R)*Math.cos(dec*R)*Math.cos(Hh*R);
  const alt=Math.asin(Math.max(-1,Math.min(1,sa)))/R;
  let ca=(Math.sin(dec*R)-sa*Math.sin(lat*R))/(Math.cos(Math.asin(Math.max(-1,Math.min(1,sa))))*Math.cos(lat*R)||1e-9);
  ca=Math.max(-1,Math.min(1,ca));let az=Math.acos(ca)/R;if(Hh>0)az=360-az;
  return {alt,az,dec};
}
function lit(s,rot,Lx,Ly,h){
  if(s.alt<1)return {f:0,x0:0,x1:0,y0:0,y1:0,d:Infinity,sx:0,sy:0};
  const d=Math.min(1e6,h/Math.tan(s.alt*R)),a=(s.az-rot)*R,sx=Math.sin(a),sy=Math.cos(a),dx=d*sx,dy=d*sy;
  const x0=Math.max(0,-dx),x1=Math.min(Lx,Lx-dx),y0=Math.max(0,-dy),y1=Math.min(Ly,Ly-dy);
  const f=Math.max(0,x1-x0)*Math.max(0,y1-y0)/(Lx*Ly);
  return {f,x0,x1,y0,y1,d,sx,sy,dx,dy};
}
function calc(){
  const p={lat:num("LAT",-66,66,28.6),n:parseInt($("MO").value)||355,hr:num("HR",5,19,12),Lx:num("LX",1000,60000,8000),Ly:num("LY",1000,60000,8000),h:num("HT",500,60000,6000),rot:num("RO",-180,180,0)};
  p.s=sun(p.lat,p.n,p.hr);p.l=lit(p.s,p.rot,p.Lx,p.Ly,p.h);
  p.ratio=p.h/Math.min(p.Lx,p.Ly);
  return p;
}
const hh=h=>{const H=Math.floor(h),m=Math.round((h-H)*60);return String(H).padStart(2,"0")+":"+String(m).padStart(2,"0")};
function render(){
  const p=calc(),ink=css("--ink"),ink2=css("--ink-2"),rule=css("--rule"),M="IBM Plex Mono, monospace";
  const SUN="#F2B138",SHD="#3A5F8A";
  $("HRL").textContent=hh(p.hr);
  const up=p.s.alt>=1;
  $("oA").textContent=up?p.s.alt.toFixed(0)+"°":"below";
  $("oZ").textContent=up?p.s.az.toFixed(0)+"°":"–";
  $("oS").textContent=up?Math.round(p.l.f*100)+"%":"0%";
  $("oR").textContent=p.ratio.toFixed(2);
  // plan
  const pl=$("pl");pl.innerHTML="";
  const k=Math.min(380/p.Lx,270/p.Ly),w=p.Lx*k,h=p.Ly*k,ox=(600-w)/2,oy=36,Y=y=>oy+h-y*k;
  pl.setAttribute("viewBox","0 0 600 "+Math.ceil(oy+h+54));
  el("rect",{x:ox,y:oy,width:w,height:h,fill:SHD,"fill-opacity":.55,stroke:"none"},pl);
  if(up&&p.l.f>0)el("rect",{x:ox+p.l.x0*k,y:Y(p.l.y1),width:(p.l.x1-p.l.x0)*k,height:(p.l.y1-p.l.y0)*k,fill:SUN,"fill-opacity":.9},pl);
  el("rect",{x:ox-7,y:oy-7,width:w+14,height:h+14,fill:"none",stroke:ink,"stroke-width":7,opacity:.85},pl);
  el("text",{x:ox+w/2,y:oy+h+30,"text-anchor":"middle",fill:ink,"font-size":13,"font-family":M},pl,`${Math.round(p.Lx)} × ${Math.round(p.Ly)} mm · walls ${Math.round(p.h)} mm`);
  // north arrow (courtyard axes rotated)
  const na=-p.rot*R,cx=ox+w+55<580?ox+w+55:560,cy=oy+40;
  if(ox>90){el("line",{x1:cx,y1:cy+22,x2:cx+Math.sin(na)*28,y2:cy+22-Math.cos(na)*28,stroke:ink,"stroke-width":2},pl);
    el("text",{x:cx+Math.sin(na)*40,y:cy+22-Math.cos(na)*40+4,"text-anchor":"middle",fill:ink,"font-size":14,"font-family":M},pl,"N");
    if(up){const a=(p.s.az-p.rot)*R;el("line",{x1:cx,y1:cy+120,x2:cx+Math.sin(a)*32,y2:cy+120-Math.cos(a)*32,stroke:SUN,"stroke-width":3},pl);
      el("circle",{cx:cx+Math.sin(a)*32,cy:cy+120-Math.cos(a)*32,r:6,fill:SUN},pl);
      el("text",{x:cx,y:cy+182,"text-anchor":"middle",fill:ink2,"font-size":13,"font-family":M},pl,"sun");}}
  $("plL").textContent=up?(p.l.f>0?"yellow = in sun":"no direct sun on the floor"):"sun below the horizon";
  // section across x
  const se=$("se");se.innerHTML="";
  const ks=Math.min(380/p.Lx,200/Math.max(p.h,p.Lx*0.2)),sw=p.Lx*ks,sh=p.h*ks,sx0=(600-sw)/2,top=34,sb=top+Math.max(sh,40)+0;
  const floor=sb;se.setAttribute("viewBox","0 0 600 "+Math.ceil(floor+54));
  const wall=Math.max(8,0.25*sw*0.06);
  el("rect",{x:sx0-wall,y:floor-sh,width:wall,height:sh,fill:ink,"fill-opacity":.8},se);
  el("rect",{x:sx0+sw,y:floor-sh,width:wall,height:sh,fill:ink,"fill-opacity":.8},se);
  // floor shaded then lit
  el("rect",{x:sx0,y:floor,width:sw,height:9,fill:SHD,"fill-opacity":.7},se);
  if(up&&p.l.f>0&&p.l.x1>p.l.x0)el("rect",{x:sx0+p.l.x0*ks,y:floor,width:(p.l.x1-p.l.x0)*ks,height:9,fill:SUN},se);
  el("line",{x1:sx0-wall-20,y1:floor+9,x2:sx0+sw+wall+20,y2:floor+9,stroke:ink2,"stroke-width":2},se);
  if(up&&Math.abs(p.l.sx)>0.02){
    const side=p.l.sx>0?1:-1,wx=side>0?sx0+sw:sx0,dxk=p.l.d*Math.abs(p.l.sx)*ks;   // horizontal run of ray in section, scaled
    const ex=wx-side*Math.min(dxk,sw*3),ey=floor-sh;   // ray from the sun-side rim down to the floor
    const lx=wx-side*dxk;
    if(dxk<=sw*3){el("line",{x1:wx,y1:floor-sh,x2:lx,y2:floor,stroke:SUN,"stroke-width":2.5,"stroke-dasharray":"7 4"},se);}
    el("line",{x1:wx+side*34,y1:floor-sh-34*Math.tan(Math.atan2(sh,dxk)),x2:wx,y2:floor-sh,stroke:SUN,"stroke-width":2.5},se);
    el("text",{x:side>0?sx0+sw+wall+10:sx0-wall-10,y:floor-sh-8,"text-anchor":side>0?"start":"end",fill:SUN,"font-size":13,"font-family":M},se,"sun");
  } else if(up){
    el("text",{x:300,y:top-8,"text-anchor":"middle",fill:SUN,"font-size":13,"font-family":M},se,"sun is along the courtyard: side walls cast no shadow in this section");}
  el("text",{x:300,y:floor+34,"text-anchor":"middle",fill:ink,"font-size":13,"font-family":M},se,`width ${Math.round(p.Lx)} mm · wall ${Math.round(p.h)} mm`);
  $("seL").textContent=up?`shadow reaches ${Number.isFinite(p.l.d)&&Math.abs(p.l.sx)*p.l.d>=p.Lx?"across the floor":Math.round(Math.abs(p.l.sx)*p.l.d)+" mm in"}`:"";
  // hourly table
  let rows="";
  for(let hr=7;hr<=17;hr++){const s=sun(p.lat,p.n,hr),l=lit(s,p.rot,p.Lx,p.Ly,p.h);
    rows+=`<tr${hr===Math.round(p.hr)?' class="now"':''}><td>${hh(hr)}</td><td>${s.alt>=1?s.alt.toFixed(0)+"°":"–"}</td><td>${s.alt>=1?s.az.toFixed(0)+"°":"–"}</td><td>${s.alt>=1?Math.round(l.f*100)+"%":"–"}</td></tr>`}
  $("tb").innerHTML=rows;
  const mn=DAYS.indexOf(p.n);$("dtL").textContent=`latitude ${p.lat.toFixed(1)}° · declination ${p.s.dec.toFixed(1)}°`;
  let r2="";
  DAYS.forEach((n,i)=>{let sum=0;for(let hr=9;hr<=15;hr++){const s=sun(p.lat,n,hr);sum+=lit(s,p.rot,p.Lx,p.Ly,p.h).f}
    const s0=sun(p.lat,n,12),l0=lit(s0,p.rot,p.Lx,p.Ly,p.h);
    r2+=`<tr${n===p.n?' class="now"':''}><td>${MN[i]}</td><td>${s0.alt.toFixed(0)}°</td><td>${Math.round(sum/7*100)}%</td><td>${Math.round(l0.f*100)}%</td></tr>`});
  $("tb2").innerHTML=r2;$("dt2L").textContent=`${Math.round(p.Lx)} × ${Math.round(p.Ly)} mm, walls ${Math.round(p.h)} mm`;
}
""")
