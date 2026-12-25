import re, pathlib
p = pathlib.Path(__file__).parent.parent / "index.html"
s = p.read_text(encoding="utf-8")

# 1) planet seed
s = s.replace("return{id:uid++,x,y,bx:x,r,ring,type,hue,life:1,",
              "return{id:uid++,x,y,bx:x,r,ring,type,hue,seed:(Math.random()*1e9)|0,life:1,")
# stars: color + twinkle phase
s = s.replace("stars.push({x:Math.random(),y:Math.random(),z:R(.1,.6),s:R(.6,2)})",
              "stars.push({x:Math.random(),y:Math.random(),z:R(.08,.65),s:R(.6,2.2),ph:R(0,6.28),c:['#ffffff','#cfe6ff','#ffe9c4','#ffc9e3'][Math.floor(Math.random()*4)]})")
# CSS: roomier ship cards
s = s.replace('<link rel="apple-touch-icon" href="icon.svg">','<link rel="apple-touch-icon" href="icon.svg"><link rel="icon" href="icon.svg">')
s = s.replace(".ship{width:74px;", ".ship{width:86px;")
s = s.replace(".ship canvas{width:40px;height:40px;margin:auto}",
              ".ship canvas{width:58px;height:58px;margin:auto;filter:drop-shadow(0 4px 10px rgba(0,0,0,.55))}")
s = s.replace("background:rgba(5,3,20,.82)", "background:linear-gradient(180deg,rgba(5,3,20,.72),rgba(10,4,34,.88))")
s = s.replace("padding-top:24px!important","padding-top:12px!important")
s = s.replace("h1{margin:0 0 4px;font-size:40px","h1{margin:0 0 2px;font-size:34px")
s = s.replace("p{margin:6px 0;opacity:.9;line-height:1.5","p{margin:4px 0;opacity:.92;line-height:1.42;font-size:14.5px")
s = s.replace("c.width=c.height=80;drawShip(c.getContext('2d'),40,42,0,s.c,24)",
              "c.width=c.height=116;drawShip(c.getContext('2d'),58,60,0,s.c,36,.45)")

ART = r'''
// ===== ترقية بصرية إجرائية: أطلس كواكب مرسوم + سفينة مفصّلة + بيئة سديمية (أوفلاين، بلا أصول خارجية) =====
const NOW=()=>performance.now()/1000;
function rng(seed){let a=seed>>>0||1;return()=>{a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
function shade(hex,amt){if(hex.length===4)hex='#'+hex[1]+hex[1]+hex[2]+hex[2]+hex[3]+hex[3];const n=parseInt(hex.slice(1),16);let r=(n>>16)+amt,g=((n>>8)&255)+amt,b=(n&255)+amt;r=Math.max(0,Math.min(255,r));g=Math.max(0,Math.min(255,g));b=Math.max(0,Math.min(255,b));return'rgb('+r+','+g+','+b+')'}
function planetSprite(p){
 const key=p.type+'|'+Math.round(p.hue)+'|'+Math.round(p.r)+'|'+p.seed;
 if(p._spr&&p._key===key)return p._spr;
 const SS=2,m=p.r*.3,size=Math.ceil((p.r+m)*2*SS),cv=document.createElement('canvas');cv.width=cv.height=size;
 const c=cv.getContext('2d');c.scale(SS,SS);const cx=p.r+m,cy=cx,r=p.r,rd=rng(p.seed),H=p.hue;
 // atmosphere
 let ag=c.createRadialGradient(cx,cy,r*.82,cx,cy,r+m);
 const atmo=p.type==='sun'?'255,170,40':p.type==='ice'?'150,225,255':p.type==='anti'?'255,70,190':'160,190,255';
 ag.addColorStop(0,'rgba('+atmo+',0)');ag.addColorStop(.8,'rgba('+atmo+','+(p.type==='sun'?.45:.15)+')');ag.addColorStop(1,'rgba('+atmo+',0)');
 c.fillStyle=ag;c.beginPath();c.arc(cx,cy,r+m,0,6.3);c.fill();
 c.save();c.beginPath();c.arc(cx,cy,r,0,6.3);c.clip();
 // base sphere, light from upper-left
 let bg=c.createRadialGradient(cx-r*.45,cy-r*.5,r*.1,cx,cy,r*1.25);
 if(p.type==='sun'){bg.addColorStop(0,'#fff6c8');bg.addColorStop(.45,'#ffd24a');bg.addColorStop(.8,'#ff941f');bg.addColorStop(1,'#e85d04')}
 else if(p.type==='ice'){bg.addColorStop(0,'#f4fdff');bg.addColorStop(.5,'#a8e2f5');bg.addColorStop(1,'#4d94c4')}
 else if(p.type==='anti'){bg.addColorStop(0,'hsl(320,75%,42%)');bg.addColorStop(.6,'hsl(305,80%,24%)');bg.addColorStop(1,'hsl(285,85%,12%)')}
 else if(p.type==='mover'){bg.addColorStop(0,'#d7dee8');bg.addColorStop(.55,'#8b98a9');bg.addColorStop(1,'#46536a')}
 else{bg.addColorStop(0,'hsl('+H+',78%,74%)');bg.addColorStop(.55,'hsl('+H+',70%,52%)');bg.addColorStop(1,'hsl('+H+',72%,30%)')}
 c.fillStyle=bg;c.fillRect(cx-r,cy-r,r*2,r*2);
 if(p.type==='gas'){
   for(let i=0;i<9;i++){const yy=cy-r+ (i+.5)*r*2/9,hh=r*2/9;
     c.fillStyle='hsla('+((H+ (i%3-1)*20+360)%360)+',62%,'+(46+((i*37)%28))+'%,.5)';
     c.beginPath();c.moveTo(cx-r,yy-hh/2);
     for(let x=-r;x<=r;x+=r/6)c.lineTo(cx+x,yy-hh/2+Math.sin(x/r*3+i*1.7)*r*.05);
     for(let x=r;x>=-r;x-=r/6)c.lineTo(cx+x,yy+hh/2+Math.sin(x/r*3+i*1.7)*r*.05);
     c.closePath();c.fill()}
   // great spot
   const sx2=cx+r*.34,sy2=cy+r*.3;
   let sp=c.createRadialGradient(sx2,sy2,1,sx2,sy2,r*.3);sp.addColorStop(0,'hsla('+((H+180)%360)+',85%,62%,.95)');sp.addColorStop(.7,'hsla('+((H+180)%360)+',80%,48%,.7)');sp.addColorStop(1,'hsla('+((H+180)%360)+',80%,48%,0)');
   c.fillStyle=sp;c.beginPath();c.ellipse(sx2,sy2,r*.3,r*.19,-.15,0,6.3);c.fill();
   c.strokeStyle='rgba(255,255,255,.35)';c.lineWidth=r*.03;c.beginPath();c.ellipse(sx2,sy2,r*.2,r*.12,-.15,0,6.3);c.stroke();
 }else if(p.type==='sun'){
   for(let i=0;i<260;i++){const a=rd()*6.28,d=Math.sqrt(rd())*r;c.fillStyle=rd()<.55?'rgba(255,246,190,.55)':'rgba(255,150,30,.4)';
     c.beginPath();c.arc(cx+Math.cos(a)*d,cy+Math.sin(a)*d,r*(.02+rd()*.05),0,6.3);c.fill()}
   for(let i=0;i<7;i++){const a=rd()*6.28,d=rd()*r*.7;c.fillStyle='rgba(190,80,0,.28)';
     c.beginPath();c.ellipse(cx+Math.cos(a)*d,cy+Math.sin(a)*d,r*.09,r*.05,rd()*3,0,6.3);c.fill()}
 }else if(p.type==='ice'){
   for(let i=0;i<14;i++){c.strokeStyle='rgba(255,255,255,'+(.35+rd()*.4)+')';c.lineWidth=1+rd()*1.6;c.beginPath();
     let x=cx+(rd()*2-1)*r*.85,y=cy+(rd()*2-1)*r*.85;c.moveTo(x,y);
     for(let k=0;k<4;k++){x+=(rd()*2-1)*r*.4;y+=(rd()*2-1)*r*.4;c.lineTo(x,y)}c.stroke()}
   for(let i=0;i<10;i++){const a=rd()*6.28,d=Math.sqrt(rd())*r*.9;c.fillStyle='rgba(120,190,235,.35)';
     c.beginPath();c.ellipse(cx+Math.cos(a)*d,cy+Math.sin(a)*d,r*(.1+rd()*.18),r*.06,rd()*3,0,6.3);c.fill()}
 }else if(p.type==='mover'){
   c.strokeStyle='rgba(30,40,60,.55)';c.lineWidth=2;
   for(let i=1;i<4;i++){c.beginPath();c.arc(cx,cy,r*i/4,0,6.3);c.stroke()}
   for(let i=0;i<8;i++){const a=i*Math.PI/4;c.beginPath();c.moveTo(cx+Math.cos(a)*r*.25,cy+Math.sin(a)*r*.25);c.lineTo(cx+Math.cos(a)*r,cy+Math.sin(a)*r);c.stroke()}
   c.fillStyle='#f5c542';for(let i=0;i<12;i++){const a=i*Math.PI/6;c.save();c.translate(cx+Math.cos(a)*r*.86,cy+Math.sin(a)*r*.86);c.rotate(a+Math.PI/2);c.fillRect(-r*.07,-r*.045,r*.14,r*.09);c.restore()}
   let core=c.createRadialGradient(cx,cy,1,cx,cy,r*.3);core.addColorStop(0,'#fff3b0');core.addColorStop(.6,'#ffb703');core.addColorStop(1,'rgba(255,140,0,0)');
   c.fillStyle=core;c.beginPath();c.arc(cx,cy,r*.3,0,6.3);c.fill();
   c.fillStyle='rgba(20,28,44,.8)';for(let i=0;i<16;i++){const a=rd()*6.28,d=r*(.35+rd()*.55);c.beginPath();c.arc(cx+Math.cos(a)*d,cy+Math.sin(a)*d,1.6,0,6.3);c.fill()}
 }else if(p.type==='anti'){
   for(let i=0;i<12;i++){c.strokeStyle='rgba(255,90,210,'+(.5+rd()*.5)+')';c.lineWidth=1.4+rd()*2;c.beginPath();
     let x=cx+(rd()*2-1)*r*.7,y=cy+(rd()*2-1)*r*.7;c.moveTo(x,y);
     for(let k=0;k<4;k++){x+=(rd()*2-1)*r*.45;y+=(rd()*2-1)*r*.45;c.lineTo(x,y)}c.stroke()}
   let core=c.createRadialGradient(cx,cy,1,cx,cy,r*.55);core.addColorStop(0,'rgba(255,160,235,.9)');core.addColorStop(1,'rgba(255,60,190,0)');
   c.fillStyle=core;c.beginPath();c.arc(cx,cy,r*.55,0,6.3);c.fill();
 }else{ // normal: continents or cratered rock
   if(rd()<.55){ // living world
     for(let i=0;i<7;i++){const bx=cx+(rd()*2-1)*r*.75,by=cy+(rd()*2-1)*r*.75,br=r*(.18+rd()*.3);
       c.fillStyle='hsla('+(85+rd()*75)+',48%,'+(30+rd()*20)+'%,.92)';c.beginPath();
       for(let k=0;k<=8;k++){const a=k/8*6.28,d=br*(.55+rd()*.65);const x=bx+Math.cos(a)*d,y=by+Math.sin(a)*d*.8;k?c.lineTo(x,y):c.moveTo(x,y)}
       c.closePath();c.fill();
       c.strokeStyle='hsla(150,70%,80%,.55)';c.lineWidth=1.4;c.stroke()}
     c.fillStyle='rgba(255,255,255,.85)';c.beginPath();c.ellipse(cx,cy-r*.92,r*.42,r*.16,0,0,6.3);c.fill();
     c.beginPath();c.ellipse(cx+r*.1,cy+r*.95,r*.36,r*.14,0,0,6.3);c.fill();
     for(let i=0;i<8;i++){c.strokeStyle='rgba(255,255,255,'+(.18+rd()*.25)+')';c.lineWidth=r*(.05+rd()*.07);c.lineCap='round';c.beginPath();
       const yy=cy+(rd()*2-1)*r*.8,xx=cx+(rd()*2-1)*r*.5;c.moveTo(xx-r*.3,yy);c.quadraticCurveTo(xx,yy-r*.1,xx+r*.32,yy);c.stroke()}
   }else{ // cratered
     for(let i=0;i<16;i++){const a=rd()*6.28,d=Math.sqrt(rd())*r*.85,x=cx+Math.cos(a)*d,y=cy+Math.sin(a)*d,cr=r*(.06+rd()*.16);
       c.fillStyle='hsla('+H+',60%,26%,.55)';c.beginPath();c.arc(x,y,cr,0,6.3);c.fill();
       c.strokeStyle='hsla('+H+',85%,80%,.75)';c.lineWidth=1.6;c.beginPath();c.arc(x,y,cr,Math.PI*.9,Math.PI*1.75);c.stroke();
       c.strokeStyle='hsla('+H+',70%,16%,.7)';c.beginPath();c.arc(x,y,cr,Math.PI*-.1,Math.PI*.75);c.stroke()}
     for(let i=0;i<40;i++){const a=rd()*6.28,d=Math.sqrt(rd())*r;c.fillStyle='hsla('+H+',50%,'+(25+rd()*45)+'%,.35)';
       c.beginPath();c.arc(cx+Math.cos(a)*d,cy+Math.sin(a)*d,r*(.015+rd()*.04),0,6.3);c.fill()}
   }
 }
 // terminator shading + rim light
 let tg=c.createRadialGradient(cx-r*.55,cy-r*.6,r*.35,cx+r*.25,cy+r*.3,r*1.45);
 tg.addColorStop(0,'rgba(255,255,255,.22)');tg.addColorStop(.55,'rgba(0,0,20,0)');
 tg.addColorStop(1,p.type==='sun'?'rgba(160,60,0,.18)':'rgba(2,0,18,.44)');
 c.fillStyle=tg;c.fillRect(cx-r,cy-r,r*2,r*2);
 c.restore();
 c.strokeStyle=p.type==='sun'?'rgba(255,220,140,.9)':'rgba(210,230,255,.55)';c.lineWidth=1.8;
 c.beginPath();c.arc(cx,cy,r-1,Math.PI*.75,Math.PI*1.65);c.stroke();
 p._spr=cv;p._key=key;p._m=m;return cv;
}
let _neb=null,_gal=null;
function nebulaTile(){if(_neb)return _neb;const cv=document.createElement('canvas');cv.width=cv.height=512;const c=cv.getContext('2d');const rd=rng(987654);
 const cols=['124,92,255','236,72,153','56,150,248','45,212,191','168,85,247'];
 for(let i=0;i<30;i++){const x=rd()*512,y=rd()*512,r=60+rd()*190,col=cols[i%cols.length];
   const al=.05+rd()*.09;
   for(const dx of[-512,0,512])for(const dy of[-512,0,512]){const g=c.createRadialGradient(x+dx,y+dy,0,x+dx,y+dy,r);
     g.addColorStop(0,'rgba('+col+','+al+')');g.addColorStop(1,'rgba('+col+',0)');
     c.fillStyle=g;c.beginPath();c.arc(x+dx,y+dy,r,0,6.3);c.fill()}}
 for(let i=0;i<160;i++){c.fillStyle='rgba(255,255,255,'+(.12+rd()*.5)+')';c.fillRect(rd()*512,rd()*512,1.3,1.3)}
 _neb=cv;return cv}
function galaxySprite(){if(_gal)return _gal;const cv=document.createElement('canvas');cv.width=cv.height=256;const c=cv.getContext('2d');const rd=rng(4242);
 let core=c.createRadialGradient(128,128,0,128,128,70);core.addColorStop(0,'rgba(255,244,214,.95)');core.addColorStop(.35,'rgba(220,190,255,.45)');core.addColorStop(1,'rgba(160,120,255,0)');
 c.fillStyle=core;c.beginPath();c.arc(128,128,70,0,6.3);c.fill();
 for(let arm=0;arm<2;arm++)for(let i=0;i<420;i++){const t=i/420,a=arm*Math.PI+t*4.4+(rd()-.5)*.55,d=8+t*112;
   c.fillStyle='rgba('+(200+rd()*55|0)+','+(190+rd()*50|0)+',255,'+(.75*(1-t)+.08)+')';
   c.beginPath();c.arc(128+Math.cos(a)*d,128+Math.sin(a)*d*.62,.6+rd()*1.7,0,6.3);c.fill()}
 _gal=cv;return cv}
'''

# replace drawShip with detailed version (helpers inserted before it)
SHIP = ART + r'''
function drawShip(ctx,x,y,rot,col,sz,thrust){
 const t=NOW();ctx.save();ctx.translate(x,y);ctx.rotate(rot);
 const fl=(thrust==null?.55:thrust)*(0.85+0.3*Math.sin(t*37)+0.12*Math.sin(t*61));
 if(fl>.03){ // engine flame, layered teardrop
   const L=sz*(0.9+1.15*fl);
   let fg=ctx.createLinearGradient(0,sz*.7,0,sz*.7+L);
   fg.addColorStop(0,'rgba(255,255,255,.95)');fg.addColorStop(.25,col);fg.addColorStop(.65,'rgba(255,140,40,.55)');fg.addColorStop(1,'rgba(255,80,0,0)');
   ctx.fillStyle=fg;ctx.beginPath();ctx.moveTo(-sz*.24,sz*.72);
   ctx.quadraticCurveTo(-sz*.3,sz*.72+L*.55,0,sz*.72+L);ctx.quadraticCurveTo(sz*.3,sz*.72+L*.55,sz*.24,sz*.72);ctx.closePath();ctx.fill();
   ctx.fillStyle='rgba(190,240,255,.9)';ctx.beginPath();ctx.ellipse(0,sz*.78,sz*.13,sz*.2*fl+2,0,0,6.3);ctx.fill();
 }
 // swept wings
 for(const sd of[-1,1]){
   let wg=ctx.createLinearGradient(0,0,sd*sz*1.15,sz*.8);
   wg.addColorStop(0,shade(col,-30));wg.addColorStop(.6,col);wg.addColorStop(1,shade(col,-70));
   ctx.fillStyle=wg;ctx.beginPath();
   ctx.moveTo(sd*sz*.16,-sz*.05);ctx.lineTo(sd*sz*1.12,sz*.62);ctx.lineTo(sd*sz*1.18,sz*.86);
   ctx.lineTo(sd*sz*.42,sz*.72);ctx.lineTo(sd*sz*.2,sz*.4);ctx.closePath();ctx.fill();
   ctx.strokeStyle='rgba(8,6,30,.55)';ctx.lineWidth=Math.max(1,sz*.05);ctx.stroke();
   ctx.strokeStyle='rgba(255,255,255,.4)';ctx.lineWidth=Math.max(1,sz*.04);ctx.beginPath();
   ctx.moveTo(sd*sz*.3,sz*.18);ctx.lineTo(sd*sz*.98,sz*.68);ctx.stroke();
   // winglet + blinking tip light
   ctx.fillStyle=shade(col,-55);ctx.beginPath();ctx.moveTo(sd*sz*1.12,sz*.62);ctx.lineTo(sd*sz*1.24,sz*.34);ctx.lineTo(sd*sz*1.2,sz*.86);ctx.closePath();ctx.fill();
   const on=Math.sin(t*4+(sd>0?0:Math.PI))>0;
   ctx.fillStyle=on?(sd>0?'#4ade80':'#f87171'):'rgba(255,255,255,.35)';
   ctx.beginPath();ctx.arc(sd*sz*1.16,sz*.72,Math.max(1.6,sz*.09),0,6.3);ctx.fill();
   // side pod
   let pg=ctx.createLinearGradient(sd*sz*.3,0,sd*sz*.62,0);
   pg.addColorStop(0,'#e8edf5');pg.addColorStop(.5,'#9aa7ba');pg.addColorStop(1,'#55637a');
   ctx.fillStyle=pg;ctx.beginPath();ctx.ellipse(sd*sz*.46,sz*.42,sz*.15,sz*.34,sd*.12,0,6.3);ctx.fill();
   ctx.fillStyle=col;ctx.beginPath();ctx.ellipse(sd*sz*.46,sz*.16,sz*.15,sz*.1,sd*.12,0,6.3);ctx.fill();
 }
 // fuselage
 let fg2=ctx.createLinearGradient(-sz*.45,0,sz*.45,0);
 fg2.addColorStop(0,'#f4f7fc');fg2.addColorStop(.38,'#c3cede');fg2.addColorStop(.72,'#7e8ea6');fg2.addColorStop(1,'#4b5a72');
 ctx.fillStyle=fg2;ctx.beginPath();
 ctx.moveTo(0,-sz*1.12);
 ctx.bezierCurveTo(sz*.34,-sz*.72,sz*.44,-sz*.1,sz*.4,sz*.55);
 ctx.lineTo(sz*.3,sz*.82);ctx.lineTo(-sz*.3,sz*.82);ctx.lineTo(-sz*.4,sz*.55);
 ctx.bezierCurveTo(-sz*.44,-sz*.1,-sz*.34,-sz*.72,0,-sz*1.12);ctx.closePath();ctx.fill();
 ctx.strokeStyle='rgba(8,6,30,.6)';ctx.lineWidth=Math.max(1,sz*.055);ctx.stroke();
 // colored spine stripe + panels
 ctx.fillStyle=col;ctx.beginPath();ctx.moveTo(0,-sz*1.12);
 ctx.bezierCurveTo(sz*.13,-sz*.8,sz*.16,-sz*.4,sz*.15,sz*.1);ctx.lineTo(-sz*.15,sz*.1);
 ctx.bezierCurveTo(-sz*.16,-sz*.4,-sz*.13,-sz*.8,0,-sz*1.12);ctx.closePath();ctx.globalAlpha=.9;ctx.fill();ctx.globalAlpha=1;
 ctx.strokeStyle='rgba(30,40,66,.45)';ctx.lineWidth=Math.max(1,sz*.035);
 for(const yy of[-.55,.28,.58]){ctx.beginPath();ctx.moveTo(-sz*.38,sz*yy);ctx.quadraticCurveTo(0,sz*(yy+.07),sz*.38,sz*yy);ctx.stroke()}
 ctx.fillStyle='rgba(30,40,66,.6)';
 for(let i=0;i<5;i++){ctx.beginPath();ctx.arc(-sz*.3,sz*(-.3+i*.24),Math.max(.8,sz*.035),0,6.3);ctx.fill();
   ctx.beginPath();ctx.arc(sz*.3,sz*(-.3+i*.24),Math.max(.8,sz*.035),0,6.3);ctx.fill()}
 // cockpit glass + pilot (helmet, visor, shoulders)
 ctx.save();ctx.beginPath();ctx.ellipse(0,-sz*.28,sz*.27,sz*.4,0,0,6.3);ctx.clip();
 let cg=ctx.createLinearGradient(-sz*.27,-sz*.68,sz*.27,sz*.12);
 cg.addColorStop(0,'#bdeaff');cg.addColorStop(.45,'#3d7ea6');cg.addColorStop(1,'#123a5c');
 ctx.fillStyle=cg;ctx.fillRect(-sz*.3,-sz*.72,sz*.6,sz*.9);
 ctx.fillStyle=shade(col,-25);ctx.beginPath();ctx.ellipse(0,sz*.14,sz*.24,sz*.17,0,Math.PI,0);ctx.fill(); // shoulders/suit
 ctx.fillStyle='#f8fafc';ctx.beginPath();ctx.arc(0,-sz*.3,sz*.19,0,6.3);ctx.fill(); // helmet
 ctx.fillStyle='#16283f';ctx.beginPath();ctx.ellipse(0,-sz*.31,sz*.145,sz*.115,0,0,6.3);ctx.fill(); // visor
 ctx.fillStyle='rgba(160,225,255,.85)';ctx.beginPath();ctx.ellipse(-sz*.05,-sz*.36,sz*.06,sz*.035,-.5,0,6.3);ctx.fill();
 ctx.fillStyle=col;ctx.fillRect(-sz*.19,-sz*.47,sz*.38,sz*.06); // helmet stripe
 ctx.fillStyle='rgba(255,255,255,.5)';ctx.beginPath();ctx.ellipse(-sz*.12,-sz*.52,sz*.07,sz*.2,-.45,0,6.3);ctx.fill(); // glass shine
 ctx.restore();
 ctx.strokeStyle='rgba(10,20,40,.7)';ctx.lineWidth=Math.max(1,sz*.05);
 ctx.beginPath();ctx.ellipse(0,-sz*.28,sz*.27,sz*.4,0,0,6.3);ctx.stroke();
 // nose light + engine nozzle
 ctx.fillStyle='#fff7cc';ctx.beginPath();ctx.arc(0,-sz*1.1,Math.max(1.4,sz*.07),0,6.3);ctx.fill();
 ctx.fillStyle='#2b3448';ctx.beginPath();ctx.moveTo(-sz*.26,sz*.8);ctx.lineTo(sz*.26,sz*.8);ctx.lineTo(sz*.2,sz*.96);ctx.lineTo(-sz*.2,sz*.96);ctx.closePath();ctx.fill();
 ctx.fillStyle='rgba(140,220,255,.95)';ctx.beginPath();ctx.ellipse(0,sz*.94,sz*.16,sz*.05,0,0,6.3);ctx.fill();
 ctx.restore();
}
'''
s, n = re.subn(r"^function drawShip\(ctx,x,y,rot,col,sz\)\{.*\}$", lambda m: SHIP.strip(), s, count=1, flags=re.M)
assert n == 1, "drawShip line not replaced"

DRAW = r'''
function draw(){g.setTransform(DPR,0,0,DPR,0,0);const t=S.t;
 const zh=(250+S.zone*55)%360,bk=zh+'|'+H;
 if(draw._bgk!==bk){draw._bgk=bk;const gr=g.createLinearGradient(0,0,0,H);
  gr.addColorStop(0,'hsl('+zh+',62%,7%)');gr.addColorStop(.55,'hsl('+((zh+24)%360)+',66%,11%)');gr.addColorStop(1,'hsl('+((zh+48)%360)+',70%,16%)');draw._bg=gr}
 g.fillStyle=draw._bg;g.fillRect(0,0,W,H);
 // nebula parallax tile
 const neb=nebulaTile(),off=((S.camY*.14)%512+512)%512;
 g.globalAlpha=.95;
 for(let x=-256;x<W;x+=512)for(let y=-512+off;y<H;y+=512)g.drawImage(neb,x,y);
 g.globalAlpha=1;
 // distant galaxies (slow parallax, wrap)
 const gal=galaxySprite();
 for(let i=0;i<2;i++){const gy=((i*977+S.camY*.05)%(H+360)+(H+360))%(H+360)-180;
   const gx=i?W*.82:W*.14,gs=i?150:210;
   g.save();g.globalAlpha=.5;g.translate(gx,gy);g.rotate(i?.6:-.4);g.drawImage(gal,-gs/2,-gs/2,gs,gs);g.restore()}
 g.save();if(S.shake>0)g.translate(R(-6,6)*S.shake,R(-6,6)*S.shake);
 // starfield: colored, twinkling, sparkle on bright ones
 for(const s of stars){const y=H-((s.y*H+S.camY*s.z)%H),tw=.55+.45*Math.sin(t*2.4+s.ph);
   g.globalAlpha=Math.min(1,(.35+s.z)*tw);g.fillStyle=s.c;
   g.beginPath();g.arc(s.x*W,y,s.s,0,6.3);g.fill();
   if(s.s>1.7){g.globalAlpha*=.55;g.strokeStyle=s.c;g.lineWidth=1;g.beginPath();
     g.moveTo(s.x*W-s.s*4,y);g.lineTo(s.x*W+s.s*4,y);g.moveTo(s.x*W,y-s.s*4);g.lineTo(s.x*W,y+s.s*4);g.stroke()}}
 g.globalAlpha=1;
 // occasional shooting star (deterministic from game time)
 const sp=(t%9)/9;if(sp<.07){const k=sp/.07,sx0=W*(.15+.6*((t/9|0)%3)/2),sy0=H*.12+k*H*.3;
   const lg=g.createLinearGradient(sx0,sy0,sx0-90,sy0-46);lg.addColorStop(0,'rgba(255,255,255,.95)');lg.addColorStop(1,'rgba(140,200,255,0)');
   g.strokeStyle=lg;g.lineWidth=2.4;g.lineCap='round';g.beginPath();g.moveTo(sx0,sy0);g.lineTo(sx0-90,sy0-46);g.stroke()}
 // planets
 for(const p of S.planets){const x=sx(pos(p)),y=sy(p.y);if(y<-190||y>H+190)continue;
  if(p.type==='hole'){
   const glow=g.createRadialGradient(x,y,2,x,y,p.ring*1.7);
   glow.addColorStop(0,'rgba(0,0,0,1)');glow.addColorStop(.3,'rgba(10,0,24,.95)');glow.addColorStop(.48,'rgba(190,60,255,.55)');glow.addColorStop(1,'rgba(60,0,100,0)');
   g.fillStyle=glow;g.beginPath();g.arc(x,y,p.ring*1.7,0,6.3);g.fill();
   // accretion disk
   g.save();g.translate(x,y);g.rotate(-.32);
   for(let k=0;k<3;k++){g.strokeStyle='rgba('+(255-k*30)+','+(170-k*40)+',80,'+(.85-k*.22)+')';g.lineWidth=5-k*1.2;
     g.setLineDash([26,14]);g.lineDashOffset=-t*(60+k*30);
     g.beginPath();g.ellipse(0,0,p.r*(1.5+k*.42),p.r*(.42+k*.13),0,0,6.3);g.stroke()}
   g.setLineDash([]);g.restore();
   g.fillStyle='#000';g.beginPath();g.arc(x,y,p.r,0,6.3);g.fill();
   g.strokeStyle='rgba(255,220,160,.95)';g.lineWidth=2.4;g.beginPath();g.arc(x,y,p.r+1.5,0,6.3);g.stroke();
   g.strokeStyle='rgba(216,140,255,.8)';g.lineWidth=2;g.beginPath();g.arc(x,y,p.r+6,t*3,t*3+4.2);g.stroke();
   continue}
  // orbit ring with moving direction chevrons
  g.strokeStyle='rgba(190,220,255,'+(p.used?.13:.3)+')';g.setLineDash([5,7]);g.lineWidth=1.5;
  g.beginPath();g.arc(x,y,p.ring,0,6.3);g.stroke();g.setLineDash([]);
  if(!p.used){g.fillStyle='rgba(190,230,255,.55)';
    for(let k=0;k<4;k++){const a=t*.7+k*Math.PI/2;g.save();g.translate(x+Math.cos(a)*p.ring,y+Math.sin(a)*p.ring);g.rotate(a+Math.PI/2);
      g.beginPath();g.moveTo(0,-4);g.lineTo(3.2,3.2);g.lineTo(-3.2,3.2);g.closePath();g.fill();g.restore()}}
  const k=.4+.6*Math.max(0,Math.min(1,p.life));
  const jx=p.life<.35?R(-1.6,1.6):0,jy=p.life<.35?R(-1.6,1.6):0;
  // gas-giant rings: back half
  if(p.type==='gas'){g.save();g.translate(x+jx,y+jy);g.rotate(-.28);
    for(let i=0;i<4;i++){g.strokeStyle='hsla('+((p.hue+35+i*12)%360)+',38%,'+(74-i*8)+'%,'+(.7-i*.13)+')';g.lineWidth=4.5-i*.7;
      g.beginPath();g.ellipse(0,0,p.r*k*(1.42+i*.17),p.r*k*(.4+i*.05),0,Math.PI,6.3);g.stroke()}
    g.restore()}
  if(p.type==='sun'){ // corona rays
    g.save();g.translate(x+jx,y+jy);
    for(let i=0;i<14;i++){const a=i/14*6.28+t*.25,L=p.r*k*(1.35+.3*Math.sin(t*3+i*1.9));
      const cg=g.createLinearGradient(0,0,Math.cos(a)*L,Math.sin(a)*L);
      cg.addColorStop(0,'rgba(255,190,60,.55)');cg.addColorStop(1,'rgba(255,110,0,0)');
      g.fillStyle=cg;g.beginPath();
      g.moveTo(Math.cos(a-.09)*p.r*k*.8,Math.sin(a-.09)*p.r*k*.8);
      g.lineTo(Math.cos(a)*L,Math.sin(a)*L);
      g.lineTo(Math.cos(a+.09)*p.r*k*.8,Math.sin(a+.09)*p.r*k*.8);g.closePath();g.fill()}
    g.restore()}
  const spr=planetSprite(p),dw=(p.r+p._m)*2*k;
  g.drawImage(spr,x+jx-dw/2,y+jy-dw/2,dw,dw);
  if(p.type==='gas'){g.save();g.translate(x+jx,y+jy);g.rotate(-.28);
    for(let i=0;i<4;i++){g.strokeStyle='hsla('+((p.hue+35+i*12)%360)+',40%,'+(78-i*8)+'%,'+(.85-i*.14)+')';g.lineWidth=4.5-i*.7;
      g.beginPath();g.ellipse(0,0,p.r*k*(1.42+i*.17),p.r*k*(.4+i*.05),0,0,Math.PI);g.stroke()}
    const rd=rng(p.seed+7);g.fillStyle='rgba(255,244,214,.8)';
    for(let i=0;i<26;i++){const a=rd()*Math.PI,rr=p.r*k*(1.4+rd()*.62);
      g.fillRect(Math.cos(a)*rr,Math.sin(a)*rr*.29,1.8,1.8)}
    g.restore()}
  if(p.type==='anti'){for(let i=0;i<3;i++){const rr=p.r+((t*34+i*22)%66);
    g.strokeStyle='rgba(255,90,210,'+(1-(rr-p.r)/66)*.8+')';g.lineWidth=3;
    g.beginPath();g.arc(x,y,rr,0,6.3);g.stroke()}}
  if(p.type==='mover'&&Math.sin(t*6)>0){g.fillStyle='#ff5d5d';g.beginPath();g.arc(x,y-p.r*k-4,3.4,0,6.3);g.fill();
    g.fillStyle='rgba(255,90,90,.35)';g.beginPath();g.arc(x,y-p.r*k-4,8,0,6.3);g.fill()}
  if(p.type==='ice'){const rd=rng(p.seed+3);g.fillStyle='rgba(255,255,255,.95)';
    for(let i=0;i<6;i++){const a=rd()*6.28,d=rd()*p.r*.8,px=x+Math.cos(a)*d,py=y+Math.sin(a)*d;
      if(Math.sin(t*3+i*2.1)>.55){g.beginPath();g.moveTo(px,py-5);g.lineTo(px+1.6,py-1.6);g.lineTo(px+5,py);g.lineTo(px+1.6,py+1.6);g.lineTo(px,py+5);g.lineTo(px-1.6,py+1.6);g.lineTo(px-5,py);g.lineTo(px-1.6,py-1.6);g.closePath();g.fill()}}}
  // crumble cracks as life drains
  if(p.life<.55&&S.cur===p){const rd=rng(p.seed+11);g.globalAlpha=Math.min(1,(.55-p.life)*2.2);
    g.strokeStyle=p.type==='sun'?'#7a2d00':'rgba(10,4,24,.85)';g.lineWidth=2;
    for(let i=0;i<6;i++){let px=x+(rd()*2-1)*p.r*.4,py=y+(rd()*2-1)*p.r*.4;g.beginPath();g.moveTo(px,py);
      for(let j=0;j<3;j++){px+=(rd()*2-1)*p.r*.5;py+=(rd()*2-1)*p.r*.5;g.lineTo(px,py)}g.stroke()}
    g.globalAlpha=1}
  if(S.cur===p&&S.state==='orbit'){
    g.strokeStyle='rgba(0,0,0,.35)';g.lineWidth=7;g.beginPath();g.arc(x,y,p.ring+7,0,6.3);g.stroke();
    g.strokeStyle=p.life<.35?'#ff5d5d':'#4ade80';g.lineWidth=4.5;g.lineCap='round';
    g.beginPath();g.arc(x,y,p.ring+7,-1.57,-1.57+6.28*Math.max(0,p.life));g.stroke();
    const ea=-1.57+6.28*Math.max(0,p.life);
    g.fillStyle='#fff';g.beginPath();g.arc(x+Math.cos(ea)*(p.ring+7),y+Math.sin(ea)*(p.ring+7),3.4,0,6.3);g.fill()}}
 // items
 for(const it of S.items){if(it.a<=0)continue;const x=sx(it.x),y=sy(it.y);if(y<-40||y>H+40)continue;
  const bob=Math.sin(t*3+(it.ph||0))*3;
  if(it.k==='star'){const pu=1+.14*Math.sin(t*5+it.x);
    const gl=g.createRadialGradient(x,y+bob,0,x,y+bob,24);gl.addColorStop(0,'rgba(255,214,80,.75)');gl.addColorStop(1,'rgba(255,180,0,0)');
    g.fillStyle=gl;g.beginPath();g.arc(x,y+bob,24,0,6.3);g.fill();
    let sg=g.createLinearGradient(x,y-12,x,y+12);sg.addColorStop(0,'#fff3b0');sg.addColorStop(.55,'#ffd24a');sg.addColorStop(1,'#f59e0b');
    g.fillStyle=sg;g.strokeStyle='rgba(146,90,0,.8)';g.lineWidth=1.2;g.beginPath();
    for(let i=0;i<10;i++){const r=(i%2?5.2:12)*pu,a=-1.57+i*.628+t*.8;const px=x+Math.cos(a)*r,py=y+bob+Math.sin(a)*r;i?g.lineTo(px,py):g.moveTo(px,py)}
    g.closePath();g.fill();g.stroke()}
  else if(it.k==='mine'){g.strokeStyle='#94a3b8';g.lineWidth=3;g.lineCap='round';
    for(let i=0;i<8;i++){const a=i*.785+t*1.4;g.beginPath();g.moveTo(x+Math.cos(a)*8,y+Math.sin(a)*8);g.lineTo(x+Math.cos(a)*15,y+Math.sin(a)*15);g.stroke();
      g.fillStyle='#cbd5e1';g.beginPath();g.arc(x+Math.cos(a)*16,y+Math.sin(a)*16,2.4,0,6.3);g.fill()}
    let mg=g.createRadialGradient(x-3,y-4,1,x,y,11);mg.addColorStop(0,'#64748b');mg.addColorStop(1,'#1e293b');
    g.fillStyle=mg;g.beginPath();g.arc(x,y,10.5,0,6.3);g.fill();
    const on=Math.sin(t*7+(it.ph||0))>0;g.fillStyle=on?'#ff3b30':'#7f1d1d';
    g.beginPath();g.arc(x,y,4,0,6.3);g.fill();
    if(on){g.fillStyle='rgba(255,59,48,.3)';g.beginPath();g.arc(x,y,9,0,6.3);g.fill()}}
  else if(it.k==='gate'){const hw=Math.max(W,420)/2+60;
    const beam=g.createLinearGradient(0,y-5,0,y+5);
    beam.addColorStop(0,'rgba(255,120,130,.25)');beam.addColorStop(.5,'rgba(255,45,70,'+(.85+.15*Math.sin(t*9))+')');beam.addColorStop(1,'rgba(255,120,130,.25)');
    g.fillStyle=beam;g.fillRect(sx(-hw),y-4,(it.x-it.gw/2)+hw,8);g.fillRect(sx(it.x+it.gw/2),y-4,hw-(it.x+it.gw/2),8);
    g.fillStyle='rgba(255,255,255,.9)';g.fillRect(sx(-hw),y-1,(it.x-it.gw/2)+hw,2);g.fillRect(sx(it.x+it.gw/2),y-1,hw-(it.x+it.gw/2),2);
    for(const ex of[it.x-it.gw/2,it.x+it.gw/2]){const px=sx(ex);
      let eg=g.createLinearGradient(px-7,0,px+7,0);eg.addColorStop(0,'#e2e8f0');eg.addColorStop(.5,'#64748b');eg.addColorStop(1,'#334155');
      g.fillStyle=eg;g.beginPath();g.roundRect(px-7,y-15,14,30,4);g.fill();
      g.fillStyle='#facc15';for(let i=0;i<3;i++)g.fillRect(px-7,y-12+i*9,14,3.4);
      g.fillStyle=Math.sin(t*9)>0?'#ff3b30':'#991b1b';g.beginPath();g.arc(px,y-19,3.6,0,6.3);g.fill()}}
  else if(it.k==='portal'){const gl=g.createRadialGradient(x,y,0,x,y,30);
    gl.addColorStop(0,'rgba(190,240,255,.95)');gl.addColorStop(.45,'rgba(56,160,248,.75)');gl.addColorStop(1,'rgba(30,80,255,0)');
    g.fillStyle=gl;g.beginPath();g.arc(x,y,30,0,6.3);g.fill();
    for(let k=0;k<3;k++){g.strokeStyle='rgba(190,235,255,'+(.95-k*.26)+')';g.lineWidth=3.4-k*.7;g.lineCap='round';
      g.beginPath();g.arc(x,y,19-k*5.5,t*(2.6+k)+(it.ph||0),t*(2.6+k)+(it.ph||0)+4.4);g.stroke()}
    g.fillStyle='#fff';for(let k=0;k<5;k++){const a=t*3.4+k*1.257;
      g.beginPath();g.arc(x+Math.cos(a)*24,y+Math.sin(a)*24,2,0,6.3);g.fill()}}
  else if(it.k==='boost'){const pu=12+2.4*Math.sin(t*8);
    const gl=g.createRadialGradient(x,y,0,x,y,26);gl.addColorStop(0,'rgba(255,170,80,.6)');gl.addColorStop(1,'rgba(255,120,0,0)');
    g.fillStyle=gl;g.beginPath();g.arc(x,y,26,0,6.3);g.fill();
    g.strokeStyle='#ffb35c';g.lineWidth=4;g.beginPath();g.arc(x,y,pu,0,6.3);g.stroke();
    g.strokeStyle='#fff2df';g.lineWidth=3.4;g.lineCap='round';g.lineJoin='round';
    for(let k=0;k<2;k++){const yy=y+5-k*8;g.beginPath();g.moveTo(x-6,yy);g.lineTo(x,yy-6);g.lineTo(x+6,yy);g.stroke()}}
  else if(it.k==='comet'){const dir=it.vx>0?1:-1;
    for(let k=0;k<5;k++){const tx=x-dir*(14+k*17),ty=y+Math.sin(t*9+k)*2.4;
      g.fillStyle='rgba(120,220,255,'+(.34-k*.06)+')';g.beginPath();g.arc(tx,ty,8.5-k*1.4,0,6.3);g.fill()}
    let hg=g.createRadialGradient(x-3,y-3,1,x,y,11);hg.addColorStop(0,'#ffffff');hg.addColorStop(.55,'#a5e3ff');hg.addColorStop(1,'#3b82c4');
    g.fillStyle=hg;g.beginPath();g.arc(x,y,9.5,0,6.3);g.fill();
    g.fillStyle='rgba(90,140,190,.6)';g.beginPath();g.arc(x+dir*3,y+2,3,0,6.3);g.fill();g.beginPath();g.arc(x-dir*2,y-3,2.2,0,6.3);g.fill()}
  else{ // shield / clock / magnet in a glowing bubble
    const col=it.k==='shield'?'#38bdf8':it.k==='clock'?'#a5f3fc':'#f472b6';
    const gl=g.createRadialGradient(x,y+bob,0,x,y+bob,27);gl.addColorStop(0,'rgba(255,255,255,.34)');gl.addColorStop(.7,col+'44');gl.addColorStop(1,'rgba(0,0,0,0)');
    g.fillStyle=gl;g.beginPath();g.arc(x,y+bob,27,0,6.3);g.fill();
    g.strokeStyle=col;g.lineWidth=2;g.globalAlpha=.85;g.beginPath();g.arc(x,y+bob,17.5,0,6.3);g.stroke();g.globalAlpha=1;
    g.save();g.translate(x,y+bob);
    if(it.k==='shield'){let sg2=g.createLinearGradient(0,-12,0,13);sg2.addColorStop(0,'#bae6fd');sg2.addColorStop(1,'#0369a1');
      g.fillStyle=sg2;g.strokeStyle='#e0f2fe';g.lineWidth=1.6;g.beginPath();
      g.moveTo(0,-12);g.quadraticCurveTo(9,-9,10,-7);g.quadraticCurveTo(10,5,0,13);g.quadraticCurveTo(-10,5,-10,-7);g.quadraticCurveTo(-9,-9,0,-12);
      g.closePath();g.fill();g.stroke();
      g.strokeStyle='rgba(255,255,255,.9)';g.lineWidth=2.4;g.lineCap='round';g.lineJoin='round';
      g.beginPath();g.moveTo(-4.5,0);g.lineTo(-1.2,3.6);g.lineTo(5,-4);g.stroke()}
    else if(it.k==='clock'){g.fillStyle='#f0fdff';g.beginPath();g.arc(0,0,11.5,0,6.3);g.fill();
      g.strokeStyle='#0e7490';g.lineWidth=2.2;g.stroke();
      g.strokeStyle='#164e63';g.lineWidth=2.4;g.lineCap='round';
      const a1=t*1.2,a2=t*.25;g.beginPath();g.moveTo(0,0);g.lineTo(Math.cos(a1)*7.5,Math.sin(a1)*7.5);g.stroke();
      g.beginPath();g.moveTo(0,0);g.lineTo(Math.cos(a2)*5,Math.sin(a2)*5);g.stroke();
      g.fillStyle='#0e7490';g.beginPath();g.arc(0,0,1.8,0,6.3);g.fill()}
    else{g.lineWidth=7;g.lineCap='butt';g.strokeStyle='#e11d48';
      g.beginPath();g.arc(0,-1,8,Math.PI,0);g.stroke();
      g.beginPath();g.moveTo(-8,-1);g.lineTo(-8,9);g.moveTo(8,-1);g.lineTo(8,9);g.stroke();
      g.fillStyle='#f8fafc';g.fillRect(-11.5,5,7,7);g.fillRect(4.5,5,7,7)}
    g.restore()}}
 // tapered glowing trail ribbon
 if(S.trail.length>1){g.lineCap='round';g.lineJoin='round';
   for(let i=1;i<S.trail.length;i++){const a=S.trail[i-1],b=S.trail[i],k=i/S.trail.length;
     g.strokeStyle=SHIPS[save.ship].c;g.globalAlpha=Math.max(0,b.l)*.75*k;
     g.lineWidth=(save.ship===4?7:5)*k+1;
     g.beginPath();g.moveTo(sx(a.x),sy(a.y));g.lineTo(sx(b.x),sy(b.y));g.stroke()}
   g.globalAlpha=1}
 // ship
 if(!S.dead){const a=absPos();let rot;
  if(S.state==='orbit')rot=Math.atan2(-Math.sin(S.ang)*S.dir,Math.cos(S.ang)*S.dir);
  else rot=Math.atan2(S.vx,S.vy);
  const thrust=S.state==='fly'?1:.4;
  if(S.invuln>0&&Math.floor(t*14)%2)g.globalAlpha=.4;
  drawShip(g,sx(a.x),sy(a.y),rot,SHIPS[save.ship].c,16,thrust);g.globalAlpha=1;
  if(S.shield>0){const pu=23+2*Math.sin(t*6);
    const gl=g.createRadialGradient(sx(a.x),sy(a.y),pu*.6,sx(a.x),sy(a.y),pu+7);
    gl.addColorStop(0,'rgba(125,211,252,0)');gl.addColorStop(.8,'rgba(125,211,252,.4)');gl.addColorStop(1,'rgba(125,211,252,0)');
    g.fillStyle=gl;g.beginPath();g.arc(sx(a.x),sy(a.y),pu+7,0,6.3);g.fill();
    g.strokeStyle='rgba(186,230,253,.95)';g.lineWidth=2.2;g.setLineDash([9,6]);g.lineDashOffset=-t*26;
    g.beginPath();g.arc(sx(a.x),sy(a.y),pu,0,6.3);g.stroke();g.setLineDash([])}
  if(S.magnet>0){g.strokeStyle='rgba(255,120,200,.4)';g.lineWidth=2;g.setLineDash([4,10]);g.lineDashOffset=t*40;
    g.beginPath();g.arc(sx(a.x),sy(a.y),200*(.8+.2*Math.sin(t*8)),0,6.3);g.stroke();g.setLineDash([])}}
 for(const p of S.parts){g.globalAlpha=Math.max(0,p.l/p.m);g.fillStyle=p.c;
   g.beginPath();g.arc(sx(p.x),sy(p.y),p.s*.75,0,6.3);g.fill()}g.globalAlpha=1;
 {if(save.bestTop>0){const by=sy(save.bestTop);if(by>-20&&by<H+20){
   g.strokeStyle='rgba(255,215,0,.75)';g.setLineDash([10,8]);g.lineWidth=2;
   g.beginPath();g.moveTo(0,by);g.lineTo(W,by);g.stroke();g.setLineDash([]);
   g.font='700 12px system-ui';g.textAlign='left';g.textBaseline='alphabetic';
   const tw=g.measureText('🏆 رقمك القياسي').width+16;
   g.fillStyle='rgba(40,28,0,.72)';g.beginPath();g.roundRect(8,by-30,tw,20,9);g.fill();
   g.fillStyle='#ffd24a';g.fillText('🏆 رقمك القياسي',16,by-16)}}}
 {const wy=sy(S.wall);if(wy<H+50){
   const wg=g.createLinearGradient(0,wy-110,0,wy+4);
   wg.addColorStop(0,'rgba(255,40,60,0)');wg.addColorStop(1,'rgba(255,40,60,.8)');
   g.fillStyle=wg;g.fillRect(0,wy-110,W,114);
   // flame tongues
   for(let x=0;x<W;x+=16){const fh=9+13*(.5+.5*Math.sin(x*.09+t*7))+6*Math.sin(x*.23-t*11);
     const fg3=g.createLinearGradient(0,wy-fh,0,wy+6);
     fg3.addColorStop(0,'rgba(255,120,40,0)');fg3.addColorStop(1,'rgba(255,70,30,.9)');
     g.fillStyle=fg3;g.beginPath();g.moveTo(x,wy+4);g.quadraticCurveTo(x+8,wy-fh,x+16,wy+4);g.closePath();g.fill()}
   g.fillStyle='#1a0208';g.fillRect(0,wy,W,H);
   g.strokeStyle='#ff7a45';g.lineWidth=3;g.beginPath();
   for(let x=0;x<=W;x+=10)g.lineTo(x,wy+Math.sin(x*.05+t*4)*4);g.stroke()}}
 g.restore();
 // vignette (pre-rendered per size)
 const vk=W+'x'+H;
 if(draw._vgk!==vk){draw._vgk=vk;const vc=document.createElement('canvas');vc.width=W;vc.height=H;const vx=vc.getContext('2d');
  const vg=vx.createRadialGradient(W/2,H*.45,Math.min(W,H)*.42,W/2,H*.5,Math.max(W,H)*.78);
  vg.addColorStop(0,'rgba(0,0,10,0)');vg.addColorStop(1,'rgba(0,0,12,.5)');
  vx.fillStyle=vg;vx.fillRect(0,0,W,H);draw._vg=vc}
 g.drawImage(draw._vg,0,0);
 // HUD pill
 g.fillStyle='rgba(8,6,32,.55)';g.strokeStyle='rgba(170,200,255,.35)';g.lineWidth=1.2;
 g.beginPath();g.roundRect(W/2-78,10,156,58,16);g.fill();g.stroke();
 g.fillStyle='#fff';g.font='800 27px system-ui';g.textAlign='center';g.textBaseline='top';
 g.strokeStyle='rgba(70,130,255,.65)';g.lineWidth=4;g.strokeText(Math.floor(S.score+S.top/10),W/2,14);
 g.fillText(Math.floor(S.score+S.top/10),W/2,14);
 g.font='600 14px system-ui';g.fillStyle='#ffe9a8';
 g.fillText('⭐ '+S.starsGot+'   |   أعلى: '+save.best,W/2,45);
 if(S.state==='orbit'&&S.hops<2&&!S.dead){g.font='700 18px system-ui';g.fillStyle='#fff';
   g.globalAlpha=.75+.25*Math.sin(t*5);g.fillText('دوس عشان تنطلق 👆',W/2,H*.82);g.globalAlpha=1}
 let my=92;for(const m of S.msgs){g.globalAlpha=Math.min(1,m.l);g.fillStyle=m.c;
   g.font='800 19px system-ui';g.strokeStyle='rgba(0,0,0,.8)';g.lineWidth=4;
   g.strokeText(m.t,W/2,my);g.fillText(m.t,W/2,my);my+=24}g.globalAlpha=1}
'''
s, n = re.subn(r"\nfunction draw\(\)\{.*?\nfunction loop", lambda m: "\n" + DRAW.strip() + "\nfunction loop", s, count=1, flags=re.S)
assert n == 1, "draw() not replaced"
for token in ["function loop", "function start(", "window.__t", "function step(", "function renderMenu"]:
    assert token in s, token

s = s.replace("setTimeout(()=>{document.getElementById('res')","setTimeout(()=>{if(!running||!S.dead)return;document.getElementById('res')")
# idle menu animation (visual only; no step(), planet never crumbles in menu)
s = s.replace("function start(){document.getElementById('menu')",
 "let idleOn=false;function idle(){if(running){idleOn=false;return}if(S&&!S.dead&&S.state==='orbit'){S.t+=1/60;S.ang+=(260/S.orR)*S.dir*.9/60;S.px=Math.cos(S.ang)*S.orR;S.py=Math.sin(S.ang)*S.orR;const a=absPos();S.trail.push({x:a.x,y:a.y,l:.5});for(const tr of S.trail)tr.l-=1/60;S.trail=S.trail.filter(tr=>tr.l>0);draw()}requestAnimationFrame(idle)}\nfunction startIdle(){if(!idleOn){idleOn=true;requestAnimationFrame(idle)}}\nfunction start(){document.getElementById('menu')")
s = s.replace("function toMenu(){running=false;", "function toMenu(){running=false;startIdle();")
s = s.replace("renderMenu();newGame();S.dead=false;draw();",
              "renderMenu();newGame();S.dead=false;draw();startIdle();")

p.write_text(s, encoding="utf-8")
print("patched", len(s))
