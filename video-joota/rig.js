// Drawing kit: characters, props, backgrounds (all original vector art)
const {createCanvas,GlobalFonts,loadImage}=require('@napi-rs/canvas');const path=require('path');
GlobalFonts.registerFromPath(path.join(__dirname,'fonts/Baloo2.ttf'),'Baloo');GlobalFonts.registerFromPath(path.join(__dirname,'fonts/Kalam-Bold.ttf'),'Kalam');
const W=1920,H=1080,INK='#2a1d1a',R=Math.random;
const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),ease=x=>{x=cl(x);return x*x*(3-2*x)},lerp=(a,b,u)=>a+(b-a)*u;
const back=x=>{x=cl(x);const c=1.9;return 1+(c+1)*(x-1)**3+c*(x-1)**2};
const rnd=s=>{let x=Math.sin(s*127.1)*43758.5453;return x-Math.floor(x)};
function fs(c,f,s=INK,w=5){if(f){c.fillStyle=f;c.fill()}if(s){c.strokeStyle=s;c.lineWidth=w;c.lineJoin='round';c.lineCap='round';c.stroke()}}
function rr(c,x,y,w,h,r,f,s=INK,lw=5){c.beginPath();c.roundRect(x,y,w,h,r);fs(c,f,s,lw)}
function el(c,x,y,a,b,f,s=INK,lw=5){c.beginPath();c.ellipse(x,y,Math.abs(a),Math.abs(b),0,0,7);fs(c,f,s,lw)}
function poly(c,p,f,s=INK,lw=5,close=true){c.beginPath();p.forEach((q,i)=>i?c.lineTo(q[0],q[1]):c.moveTo(q[0],q[1]));if(close)c.closePath();fs(c,f,s,lw)}
function line(c,p,s,w){poly(c,p,null,s,w,false)}
function txt(c,s,x,y,size,col='#fff',o={}){c.save();c.translate(x,y);if(o.rot)c.rotate(o.rot);if(o.sc!=null)c.scale(Math.max(.001,o.sc),Math.max(.001,o.sc));c.font=`${o.w||800} ${size}px ${o.f||'Baloo'}`;c.textAlign=o.al||'center';c.textBaseline='middle';
 if(o.st!==null){c.strokeStyle=o.st||INK;c.lineWidth=o.sw||size*.2;c.lineJoin='round';c.strokeText(s,0,0)}c.fillStyle=col;c.fillText(s,0,0);c.restore()}
function limb(c,a,b,l1,l2,bend,w,col,hand){let dx=b[0]-a[0],dy=b[1]-a[1],d=Math.hypot(dx,dy)||1,m=(l1+l2)*.995;if(d>m){dx*=m/d;dy*=m/d;d=m}
 const A=Math.atan2(dy,dx),k=Math.acos(cl((l1*l1+d*d-l2*l2)/(2*l1*d),-1,1))*bend,e=[a[0]+Math.cos(A+k)*l1,a[1]+Math.sin(A+k)*l1],h=[a[0]+dx,a[1]+dy];
 const P=()=>{c.beginPath();c.moveTo(...a);c.quadraticCurveTo(e[0],e[1],e[0]*.96+h[0]*.04,e[1]*.96+h[1]*.04);c.lineTo(...h)};
 P();fs(c,null,INK,w+9);P();fs(c,null,col,w);if(hand)el(c,h[0],h[1],w*.56,w*.56,hand,INK,4);return h}
const WHO={
 neha:{skin:'#d3a073',top:'#1f7a78',leg:'#2b2f45',shoe:'#4a2a2a',hair:'#1c1210'},
 mohan:{skin:'#b77f52',top:'#f3ead6',leg:'#f3ead6',shoe:'#6b3d22',hair:'#b9b4ad'},
 mohany:{skin:'#b77f52',top:'#f3ead6',leg:'#f3ead6',shoe:'#6b3d22',hair:'#2a201c'},
 sohan:{skin:'#c98d5e',top:'#e8662e',leg:'#2f3550',shoe:'#f4f1ea',hair:'#1a1210'},
 sohano:{skin:'#b98259',top:'#8b8f98',leg:'#4a4a55',shoe:'#4b3a30',hair:'#77706b'},
 ravi:{skin:'#c98d5e',top:'#2f7fd1',leg:'#39414f',shoe:'#f4f1ea',hair:'#1f1512'},
 kaka:{skin:'#a56a42',top:'#efe6d2',leg:'#e9dfc8',shoe:'#7a4a2b',hair:'#f0eee9'},
 maa:{skin:'#c58a5c',top:'#c2446a',leg:'#c2446a',shoe:'#7a4a2b',hair:'#2a1d1a'},
 seth:{skin:'#bd8456',top:'#7b3fa0',leg:'#2e2a33',shoe:'#1c1a1f',hair:'#15100f'},
 bittu:{skin:'#c48a5b',top:'#8e2140',leg:'#33415c',shoe:'#f4f1ea',hair:'#1b1210'},
 bua:{skin:'#b97f54',top:'#1f7f86',leg:'#1f7f86',shoe:'#7a4a2b',hair:'#8d8782'},
 stu:{skin:'#c98d5e',top:'#f7f7f2',leg:'#2a3f6b',shoe:'#8a6a4a',hair:'#1b1210'},
 btu:{skin:'#a9704a',top:'#f7f7f2',leg:'#2a3f6b',shoe:'#8a6a4a',hair:'#231612'},
 pah:{skin:'#b87a4e',top:'#b87a4e',leg:'#b87a4e',shoe:'#b87a4e',hair:'#1b1210'},
 pbh:{skin:'#c98d5e',top:'#c98d5e',leg:'#c98d5e',shoe:'#c98d5e',hair:'#2a1a12'},
 a:{skin:'#b87a4e',top:'#5aa469',leg:'#5b4a3f',shoe:'#333',hair:'#1f1512'},b:{skin:'#d09a6c',top:'#e08a3c',leg:'#2f3b52',shoe:'#333',hair:'#2a1a12'},
 w1:{skin:'#c98d5e',top:'#3aa39a',leg:'#3aa39a',shoe:'#7a4a2b',hair:'#1f1512'},w2:{skin:'#a9704a',top:'#e0a030',leg:'#e0a030',shoe:'#7a4a2b',hair:'#1f1512'}};
// o:{x,y,s,who,f(face dir),t,talk,mood,walk,la,ra,sit,look,shades}
function ch(c,o){const p=WHO[o.who],t=o.t||0,s=o.s||1,fem=['maa','bua','w1','w2','neha'].includes(o.who),seed=o.who.charCodeAt(0),br=Math.sin(t*2.3+seed)*3;
 c.save();c.translate(o.x,o.y);c.scale(s*(o.f||1),s);
 if(!o.nosh){c.globalAlpha=.22;el(c,0,4,105,16,'#000',null);c.globalAlpha=1}
 const wk=o.walk?t*8:0,hop=o.walk?-Math.abs(Math.sin(wk))*8:0;c.translate(0,hop);const lean=o.lean||0;
 const hip=[0,-150],sh=[lean,-292+br];
 if(o.sit){limb(c,[-22,-120],[70,-4],80,85,-1,36,p.leg);limb(c,[22,-120],[110,-4],80,85,-1,36,p.leg);rr(c,48,-20,62,24,10,p.shoe);rr(c,90,-20,62,24,10,p.shoe);c.translate(0,30)}
 else if(!fem)for(const q of[0,1]){const ph=wk+q*Math.PI,fx=(q?26:-26)+(o.walk?Math.sin(ph)*62:0),fy=-14-(o.walk?Math.max(0,Math.cos(ph))*30:0);limb(c,[q?20:-20,hip[1]],[fx,fy],72,72,-1,38,p.leg);rr(c,fx-22,fy-8,62,24,11,p.shoe)}
 const LA=o.la||[-62,-130+(o.walk?Math.sin(wk)*14:0)],RA=o.ra||[62,-130-(o.walk?Math.sin(wk)*14:0)];
 const arm=(a,k)=>limb(c,[lean+k*50,-272+br],[a[0],a[1]],74,74,k*(o.bend||1),30,o.who==='kaka'?p.top:p.top,p.skin);
 if(!o.front)arm(LA,-1);
 if(o.back)o.back(c);
 // body
 if(o.who==='neha'){for(const q of[-22,22]){limb(c,[q,-90],[q,-14],40,40,-1,30,p.leg);rr(c,q-20,-20,52,22,10,p.shoe)}c.beginPath();c.moveTo(sh[0]-54,sh[1]+10);c.quadraticCurveTo(-56,-200,-66,-62);c.lineTo(66,-62);c.quadraticCurveTo(56,-200,sh[0]+54,sh[1]+10);c.quadraticCurveTo(sh[0],sh[1]-26,sh[0]-54,sh[1]+10);fs(c,p.top);line(c,[[-62,-78],[62,-78]],'#f3b62c',6);
  line(c,[[sh[0]-24,sh[1]-4],[sh[0]+6,sh[1]+96]],'#fff6dc',5);line(c,[[sh[0]+30,sh[1]-4],[sh[0]+6,sh[1]+96]],'#fff6dc',5);rr(c,sh[0]-16,sh[1]+92,44,56,6,'#fff',INK,4);rr(c,sh[0]-6,sh[1]+100,22,20,3,'#7ccbf0',INK,2)}
 else if(fem){c.beginPath();c.moveTo(sh[0]-54,sh[1]+8);c.quadraticCurveTo(-66,-190,-80,-6);c.lineTo(80,-6);c.quadraticCurveTo(66,-190,sh[0]+54,sh[1]+8);c.quadraticCurveTo(sh[0],sh[1]-26,sh[0]-54,sh[1]+8);fs(c,p.top);
  c.beginPath();c.moveTo(sh[0]-46,sh[1]+4);c.quadraticCurveTo(20,-210,74,-60);c.lineTo(80,-14);c.quadraticCurveTo(0,-170,sh[0]-56,sh[1]+40);c.closePath();fs(c,o.who==='maa'?'#f0b445':o.who==='bua'?'#e8743c':'#f7e3b0',INK,4);line(c,[[-76,-26],[76,-26]],'#f0b445',7)}
 else{const bl=o.who==='seth'?88:62;c.beginPath();c.moveTo(sh[0]-58,sh[1]+14);c.quadraticCurveTo(sh[0]-bl-6,-200,-bl+8,-128);c.lineTo(bl-8,-128);c.quadraticCurveTo(sh[0]+bl+6,-200,sh[0]+58,sh[1]+14);c.quadraticCurveTo(sh[0],sh[1]-24,sh[0]-58,sh[1]+14);fs(c,p.top);
  if(o.who[0]==='m'){c.beginPath();c.moveTo(sh[0]-58,sh[1]+14);c.quadraticCurveTo(-70,-200,-56,-146);c.lineTo(-14,-146);c.lineTo(sh[0]-8,sh[1]+16);c.closePath();fs(c,'#7a3f2a',INK,4);c.beginPath();c.moveTo(sh[0]+58,sh[1]+14);c.quadraticCurveTo(70,-200,56,-146);c.lineTo(16,-146);c.lineTo(sh[0]+10,sh[1]+16);c.closePath();fs(c,'#7a3f2a',INK,4);for(let i=0;i<3;i++)el(c,1,-262+i*32,4,4,'#d9b13b',INK,2)}
  if(o.who.startsWith('sohan')){line(c,[[sh[0],sh[1]+16],[0,-132]],'rgba(40,20,20,.45)',4);poly(c,[[sh[0]-26,sh[1]-8],[sh[0],sh[1]+26],[sh[0]+26,sh[1]-8]],p.skin,INK,4);if(o.gold){c.beginPath();c.arc(sh[0],sh[1]+2,34,.2,Math.PI-.2);fs(c,null,INK,11);c.beginPath();c.arc(sh[0],sh[1]+2,34,.2,Math.PI-.2);fs(c,null,'#f3c53c',6)}rr(c,sh[0]+16,sh[1]+52,30,30,4,p.top,INK,3)}
  if(o.who==='ravi'||o.who==='bittu'){line(c,[[sh[0],sh[1]],[0,-132]],o.who==='bittu'?'#5f132a':'#1d5fa5',4);poly(c,[[sh[0]-22,sh[1]-6],[sh[0],sh[1]+24],[sh[0]+22,sh[1]-6]],'#fff',INK,4)}
  if(o.who==='stu'||o.who==='btu'){line(c,[[sh[0],sh[1]],[0,-132]],'#b9b9b0',4);poly(c,[[sh[0]-6,sh[1]+4],[sh[0]+8,sh[1]+4],[sh[0]+12,sh[1]+74],[sh[0]+1,sh[1]+90],[sh[0]-10,sh[1]+74]],'#2a3f6b',INK,3)}
  if(o.who==='pah'||o.who==='pbh'){c.beginPath();c.moveTo(sh[0]-34,sh[1]+52);c.quadraticCurveTo(sh[0]-6,sh[1]+72,sh[0]+4,sh[1]+50);c.quadraticCurveTo(sh[0]+20,sh[1]+72,sh[0]+42,sh[1]+50);fs(c,null,'rgba(60,25,15,.6)',5);poly(c,[[-60,-168],[60,-168],[62,-92],[8,-92],[0,-118],[-8,-92],[-62,-92]],'#d5303a',INK,5)}
  if(o.who==='kaka'){c.beginPath();c.moveTo(sh[0]-52,sh[1]+4);c.quadraticCurveTo(sh[0],sh[1]+34,sh[0]+52,sh[1]+4);c.lineTo(sh[0]+44,sh[1]+110);c.lineTo(sh[0]+18,sh[1]+104);c.lineTo(sh[0]+20,sh[1]+40);c.quadraticCurveTo(sh[0],sh[1]+52,sh[0]-54,sh[1]+30);c.closePath();fs(c,'#d64533',INK,4);for(let i=0;i<4;i++)line(c,[[sh[0]+21,sh[1]+52+i*13],[sh[0]+44,sh[1]+55+i*13]],'#f6d9c5',3)}
  if(o.who==='seth'){c.beginPath();c.arc(sh[0],sh[1]+2,34,.2,Math.PI-.2);fs(c,null,INK,12);c.beginPath();c.arc(sh[0],sh[1]+2,34,.2,Math.PI-.2);fs(c,null,'#f3c53c',7);for(const[a,b]of[[-40,-230],[34,-200],[-30,-165],[44,-250]])el(c,a,b,9,9,'#c48be0',null)}}
 // head
 c.save();c.translate(sh[0]+(o.hx||0),sh[1]-66+(o.talk||0)*-3);c.rotate((o.tilt||0)+Math.sin(t*1.3+seed)*.018);
 rr(c,-15,36,30,34,8,p.skin,INK,4);
 if(o.who==='maa'||o.who==='bua'){el(c,-54,12,30,30,p.hair)}if(o.who==='w1')rr(c,-62,-20,34,120,16,p.hair);if(o.who==='w2'||o.who==='neha')rr(c,-66,-30,130,92,40,p.hair);
 c.beginPath();c.moveTo(-54,-14);c.bezierCurveTo(-56,-76,56,-76,54,-14);c.bezierCurveTo(54,34,30,58,0,58);c.bezierCurveTo(-30,58,-54,34,-54,-14);fs(c,p.skin);
 el(c,-54,2,11,15,p.skin,INK,4);
 if(o.who==='kaka'){c.beginPath();c.moveTo(-60,-14);c.bezierCurveTo(-74,-92,70,-100,60,-16);c.bezierCurveTo(24,-40,-20,-38,-60,-14);fs(c,'#e58a2f');line(c,[[-52,-34],[20,-70]],'#b9621a',5);line(c,[[-34,-28],[44,-58]],'#b9621a',5);poly(c,[[-56,-20],[-92,14],[-74,30],[-50,-2]],'#e58a2f',INK,4)}
 else if(fem){c.beginPath();c.moveTo(-58,4);c.bezierCurveTo(-70,-88,70,-88,57,2);c.bezierCurveTo(44,-34,10,-44,2,-52);c.bezierCurveTo(-10,-40,-46,-30,-58,4);fs(c,p.hair);el(c,8,-26,5,5,'#d5203a',null);if(o.who==='bua')for(const ex of[-8,34]){c.beginPath();c.arc(ex,-4,20,0,7);fs(c,null,'#5b3a24',4)}if(o.who==='maa'||o.who==='bua'){line(c,[[-30,-54],[-8,-46]],'#a9a29c',4);line(c,[[24,-52],[42,-34]],'#a9a29c',4)}}
 else{c.beginPath();c.moveTo(-58,-2);c.bezierCurveTo(-76,-92,40,-100,60,-40);c.bezierCurveTo(56,-28,54,-22,53,-14);c.bezierCurveTo(30,-34,-10,-30,-36,-40);c.bezierCurveTo(-44,-26,-48,-12,-50,0);c.closePath();fs(c,p.hair)}
 const m=o.mood||'ok',bl=((t+seed*.37)%3.4)<.13,lk=(o.look==null?6:o.look);
 if(o.who==='seth'&&!o.noshade){rr(c,-26,-20,38,26,9,'#17151b',INK,4);rr(c,20,-20,36,26,9,'#17151b',INK,4);line(c,[[12,-12],[20,-12]],INK,5);line(c,[[-18,-14],[-8,-6]],'#8a86a0',4)}
 else for(const ex of[-8,34]){if(bl||m==='shut')line(c,[[ex-11,-4],[ex,0],[ex+11,-4]],INK,5);else{const eh=m==='wow'?18:m==='sus'?9:13.5;el(c,ex,-5,m==='wow'?15:12,eh,'#fff',INK,4);el(c,ex+lk*.6,-4+(o.lookY||0),m==='wow'?5:6.5,m==='wow'?5:6.5,INK,null)}
  const by=m==='wow'?-34:-27,tl=m==='sad'?-7:m==='mad'||m==='sus'?7:0,k=ex<10?1:-1;line(c,[[ex-13,by+(k>0?-tl:tl)],[ex+13,by+(k>0?tl:-tl)]],o.who==='kaka'?'#f0eee9':INK,o.who==='kaka'?9:6)}
 c.beginPath();c.moveTo(16,0);c.quadraticCurveTo(29,14,14,17);fs(c,null,INK,4);
 const mo=cl(o.talk||0),my=33;
 if(mo>.12){el(c,14,my,15+mo*4,3+mo*13,'#6d1a1f',INK,4);if(mo>.45)el(c,14,my+mo*9,9,4,'#e0656c',null)}
 else{c.beginPath();if(m==='sad'||m==='wow'){m==='wow'?c.ellipse(14,my+2,8,10,0,0,7):(c.moveTo(0,my+5),c.quadraticCurveTo(14,my-7,28,my+5))}else if(m==='happy'){c.moveTo(-6,my-5);c.quadraticCurveTo(14,my+18,34,my-6)}else{c.moveTo(0,my);c.quadraticCurveTo(14,my+7,28,my-1)}fs(c,m==='wow'?'#6d1a1f':null,INK,5)}
 if(o.who==='kaka'){c.beginPath();c.moveTo(14,17);c.bezierCurveTo(-6,14,-20,24,-26,36);c.bezierCurveTo(-8,32,4,30,14,25);c.bezierCurveTo(24,30,38,32,52,34);c.bezierCurveTo(46,20,34,14,14,17);fs(c,'#f6f4ef',INK,4)}
 if(o.who[0]==='m'&&o.who!=='maa'){c.beginPath();c.moveTo(14,18);c.bezierCurveTo(-4,14,-14,22,-16,32);c.bezierCurveTo(0,28,30,28,46,31);c.bezierCurveTo(42,20,30,14,14,18);fs(c,p.hair,INK,4);if(o.who==='mohan'){for(const ex of[-8,34]){c.beginPath();c.arc(ex,-4,19,0,7);fs(c,null,INK,4)}line(c,[[11,-5],[15,-5]],INK,4);line(c,[[-27,-6],[-52,-10]],INK,4)}}
 if(o.who==='sohano'){for(let i=0;i<9;i++)el(c,-22+i*8,46+(i%2)*5,2,2,'#5a524d',null)}
 if(o.who==='seth'||o.who==='a'||o.who==='pah'||o.who==='pbh'){c.beginPath();c.moveTo(-8,24);c.quadraticCurveTo(14,14,36,23);c.quadraticCurveTo(14,24,-8,24);fs(c,INK,INK,4)}
 if(o.tear){const q=(t*.6)%1;c.globalAlpha=1-q*.6;el(c,38,12+q*34,5,8,'#7cc7f2',INK,2.5);c.globalAlpha=1}
 if(o.sweat){const q=(t*.8)%1;el(c,-34,-28+q*36,6,9,'#8fd2f5',INK,3)}
 c.restore();
 if(o.mid)o.mid(c);if(o.front)arm(LA,-1);arm(RA,1);if(o.hold){c.save();c.translate(...RA);o.hold(c);c.restore()}
 c.restore()}
// ---- props ----
function bundle(c,x,y,s,red,o={}){c.save();c.translate(x,y);c.scale(s,s);if(o.rot)c.rotate(o.rot);const f=red?'#d5303a':'#efe5cf',d=red?'#a11f2a':'#c9b78f';
 c.beginPath();c.moveTo(-92,0);c.bezierCurveTo(-128,-70,-72,-128,-22,-122);c.lineTo(22,-122);c.bezierCurveTo(74,-128,128,-68,92,0);c.closePath();fs(c,f);
 c.beginPath();c.moveTo(-14,-120);c.quadraticCurveTo(-50,-60,-62,-8);c.moveTo(10,-118);c.quadraticCurveTo(20,-60,14,-10);c.moveTo(20,-118);c.quadraticCurveTo(66,-70,72,-14);fs(c,null,d,5);
 c.beginPath();c.moveTo(0,-126);c.bezierCurveTo(-60,-176,-76,-128,-16,-118);c.bezierCurveTo(-20,-110,20,-110,16,-118);c.bezierCurveTo(76,-128,60,-176,0,-126);fs(c,f);
 if(o.n)txt(c,o.n,0,-50,62,red?'#ffe08a':'#7a3b1e',{sw:red?12:.1,st:red?INK:'#efe5cf'});
 if(o.tag){line(c,[[30,-112],[64,-70]],INK,4);rr(c,30,-72,124,54,8,'#fff6dc',INK,4);txt(c,o.tag,92,-44,30,INK,{st:null,f:'Kalam'})}c.restore()}
function wheel(c,x,y,r,a){el(c,x,y,r,r,'#5b3a24');el(c,x,y,r*.76,r*.76,'#d9b48a',INK,4);for(let i=0;i<8;i++){const q=a+i*Math.PI/4;line(c,[[x,y],[x+Math.cos(q)*r*.78,y+Math.sin(q)*r*.78]],'#5b3a24',8)}el(c,x,y,12,12,'#5b3a24')}
// cart: y=ground, list=[{red,n,tag}]
function cart(c,x,y,s,a,list,o={}){c.save();c.translate(x,y);c.scale(s,s);c.globalAlpha=.2;el(c,0,6,340,20,'#000',null);c.globalAlpha=1;if(o.rot)c.rotate(o.rot);
 const pos=[[-200,0],[-65,0],[70,0],[205,0],[-130,-100],[5,-100],[140,-100]];
 wheel(c,-150,-62,62,a);
 (list||[]).map((b,i)=>({b,i})).filter(q=>q.b).sort((p,q)=>q.i<4&&p.i>=4?-1:0).forEach(({b,i})=>bundle(c,pos[i][0],-152+(i>3&&!(list[i-4]||list[i-3])?0:pos[i][1]),.86,b.red,b));
 rr(c,-310,-158,620,34,8,'#b5763f');line(c,[[-300,-141],[300,-141]],'#8c5629',4);line(c,[[300,-140],[450,-190]],INK,24);line(c,[[300,-140],[450,-190]],'#b5763f',14);wheel(c,150,-62,62,a);c.restore()}
const ALL=[{},{},{},{},{},{},{red:1}];
function phone(c,x,y,s,o={}){c.save();c.translate(x,y);c.scale(s,s);c.rotate(o.rot||0);rr(c,-150,-290,300,580,38,'#1d1b22');rr(c,-132,-258,264,516,16,o.bg||'#e8f3e4',INK,3);if(o.draw)o.draw(c);c.restore()}
function hphone(c){c.save();c.rotate(.2);rr(c,-15,-46,30,58,7,'#1d1b22',INK,3);rr(c,-10,-40,20,42,3,'#a9e0ff',null);c.restore()}
function cash(c,x,y,s,rot=0){c.save();c.translate(x,y);c.scale(s,s);c.rotate(rot);for(let i=4;i>=0;i--)rr(c,-78+i*2,-40-i*7+14,156,72,7,i%2?'#8fc3a0':'#a9d8b6',INK,4);el(c,0,8,20,20,'#e6f5e6',INK,3);txt(c,'₹',0,10,28,'#2f6e46',{st:null});rr(c,-16,-26,32,70,2,'#f6e7b4',INK,3);txt(c,'500',0,9,18,'#7a3b1e',{st:null});c.restore()}
function coin(c,x,y,r,a=0){c.save();c.translate(x,y);c.scale(Math.max(.15,Math.abs(Math.cos(a))),1);el(c,0,0,r,r,'#f6c637');el(c,0,0,r*.74,r*.74,'#ffdf73',INK,3);txt(c,'₹',0,2,r,'#8a5a10',{st:null});c.restore()}
const ITEM={
 tshirt(c,k='#3f8fe0'){poly(c,[[-40,-60],[-90,-34],[-72,6],[-50,-6],[-50,72],[50,72],[50,-6],[72,6],[90,-34],[40,-60],[18,-48],[-18,-48]],k)},
 jhumka(c){for(const x of[-40,40]){c.save();c.translate(x,0);el(c,0,-52,13,13,'#f6c637');line(c,[[0,-38],[0,-20]],INK,6);c.beginPath();c.moveTo(-34,30);c.quadraticCurveTo(-32,-24,0,-24);c.quadraticCurveTo(32,-24,34,30);c.closePath();fs(c,'#f3b62c');for(let i=-2;i<3;i++)el(c,i*15,42,7,9,'#e0436b',INK,3);el(c,0,8,9,9,'#2fa58d',INK,3);c.restore()}},
 sheet(c,k='#e8729a'){rr(c,-86,-30,172,82,12,k);rr(c,-86,-62,172,40,12,'#f8d9e4');for(let i=0;i<4;i++)el(c,-58+i*39,14,11,11,'#fff3c4',INK,3);line(c,[[-84,52],[84,52]],INK,5)},
 kitchen(c){rr(c,-74,-34,72,96,10,'#e0533d');rr(c,-80,-56,84,26,8,'#ffd95e');c.beginPath();c.arc(48,14,22,-1.4,1.4);fs(c,null,INK,16);rr(c,6,-22,48,80,8,'#3aa39a')},
 jacket(c,k='#d9772b'){poly(c,[[-46,-70],[-96,-40],[-92,62],[-60,64],[-56,-4],[-54,76],[54,76],[56,-4],[60,64],[92,62],[96,-40],[46,-70],[20,-58],[-20,-58]],k);line(c,[[0,-56],[0,74]],INK,6);for(const y of[-22,14,48]){line(c,[[-54,y],[-6,y]],'#a8551a',5);line(c,[[6,y],[54,y]],'#a8551a',5)}},
 jeans(c,o={}){const b=o.bad;c.beginPath();c.moveTo(-50,-76);c.lineTo(50,-76);c.lineTo(62,b===1?20:84);c.lineTo(16,b===1?20:84);c.lineTo(0,-20);c.lineTo(-16,84);c.lineTo(-62,84);c.closePath();fs(c,b?'#5d7fa8':'#2f5fa8');line(c,[[-50,-58],[50,-58]],'#f3b62c',4);line(c,[[0,-58],[0,-24]],b===2?'#d5303a':'#f3b62c',b===2?9:4);if(b===3){el(c,-32,30,17,12,'#2b211c',null);el(c,26,4,13,17,'#2b211c',null);el(c,34,52,10,8,'#2b211c',null)}if(!b)rr(c,18,-50,28,24,4,'#fff',INK,3)},
 nighty(c,k='#7fb77e'){poly(c,[[-26,-82],[-70,-50],[-58,-18],[-38,-28],[-64,84],[64,84],[38,-28],[58,-18],[70,-50],[26,-82],[0,-62]],k);for(let i=0;i<9;i++)el(c,-34+(i%3)*34,-8+Math.floor(i/3)*32,5.5,5.5,'#fff6dc',null);line(c,[[-60,70],[60,70]],'#fff6dc',6)}};
function item(c,k,x,y,s=1,rot=0,a){c.save();c.translate(x,y);c.scale(Math.max(.001,s),Math.max(.001,s));c.rotate(rot);ITEM[k](c,a);c.restore()}
// ---- backgrounds (cached) ----
const C={};function bg(k,f,w=W,h=H){if(!C[k]){const v=createCanvas(w,h);f(v.getContext('2d'));C[k]=v}return C[k]}
const SKY={dawn:['#f7a76c','#fde0b0'],day:['#7ccbf0','#dff3fb'],eve:['#6a4a8c','#f49a6b'],night:['#141a3a','#36406e']};
const SIGN=['श्री बालाजी टेक्सटाइल','गुप्ता होलसेल','न्यू फैशन हाउस','शर्मा ट्रेडर्स','लक्ष्मी कलेक्शन','राजू जनरल स्टोर','मोहन एंड संस','पूजा साड़ी सेंटर'];
const PAL=['#e9b98f','#c9d6a4','#e6a79a','#a9cbd6','#e8d08c','#c8aed4','#f0c3a0','#9fc7b0'];
function street(tm,open){return bg('st'+tm+open,c=>{const g=c.createLinearGradient(0,0,0,760);g.addColorStop(0,SKY[tm][0]);g.addColorStop(1,SKY[tm][1]);c.fillStyle=g;c.fillRect(0,0,3840,H);
 if(tm==='night'){for(let i=0;i<120;i++)el(c,rnd(i)*3840,rnd(i+300)*330,2,2,'#fff',null)}
 for(let r=0;r<2;r++)for(let i=0;i<8;i++){const x=r*1920+i*240,q=i;c.globalAlpha=.45;c.fillStyle=tm==='night'?'#0d1230':'#a87f6d';c.fillRect(x+30,90+rnd(q)*110,170,600);c.globalAlpha=1}
 for(let r=0;r<2;r++)for(let i=0;i<5;i++){const x=r*1920+i*384,top=150+rnd(i+9)*90;rr(c,x+6,top,372,650,4,PAL[(i*3)%8]);
  for(let j=0;j<2;j++){rr(c,x+54+j*160,top+44,110,120,6,tm==='night'||tm==='eve'?'#ffd98a':'#6f8fa3');line(c,[[x+109+j*160,top+44],[x+109+j*160,top+164]],INK,4);rr(c,x+44+j*160,top+164,130,14,3,'#8c6a55')}
  rr(c,x+18,430,348,66,8,['#b3282d','#1f5f8b','#2f7a4b','#7b3fa0','#b0561c'][i]);txt(c,SIGN[i],x+192,466,35,'#fff6dc',{st:null});
  if(open){rr(c,x+36,540,312,256,4,'#4b332b');for(let a=0;a<3;a++)for(let b=0;b<6;b++)rr(c,x+52+b*47,590+a*66,42,38,5,PAL[(a*5+b*3+i)%8],INK,3)}
  else{rr(c,x+36,540,312,256,4,'#a9b0b5');for(let a=0;a<11;a++)line(c,[[x+40,562+a*22],[x+344,562+a*22]],'#7f878d',4);rr(c,x+176,760,32,24,4,'#d9b13b',INK,4)}
  c.beginPath();for(let a=0;a<8;a++){const ax=x+14+a*44.5;poly(c,[[ax,500],[ax+44.5,500],[ax+44.5,548],[ax+22,562],[ax,548]],a%2?'#fff6dc':['#d5303a','#2f7fd1','#2fa06a','#e08a2a','#c2446a'][i],INK,3)}}
 for(let i=0;i<4;i++){c.beginPath();c.moveTo(i*960,230+i%2*30);c.quadraticCurveTo(i*960+480,330,i*960+960,230+(i+1)%2*30);fs(c,null,INK,4)}
 c.fillStyle='#b9a28f';c.fillRect(0,796,3840,44);line(c,[[0,796],[3840,796]],INK,5);c.fillStyle='#857a78';c.fillRect(0,838,3840,300);line(c,[[0,838],[3840,838]],INK,5);
 for(let i=0;i<90;i++){c.globalAlpha=.18;el(c,rnd(i+50)*3840,870+rnd(i+70)*200,20+rnd(i)*40,4,'#3d3433',null)}c.globalAlpha=1;
 const tint={dawn:'rgba(255,150,70,.13)',eve:'rgba(120,50,110,.26)',night:'rgba(14,18,70,.5)'}[tm];if(tint){c.fillStyle=tint;c.fillRect(0,0,3840,H)}},3840)}
function room(k){return bg('rm'+k,c=>{c.fillStyle=k==='n'?'#8a7a94':'#f1cf9e';c.fillRect(0,0,W,H);c.fillStyle=k==='n'?'#74647f':'#e3b67c';c.fillRect(0,560,W,300);line(c,[[0,560],[W,560]],INK,4);c.fillStyle=k==='n'?'#5b4650':'#b8734a';c.fillRect(0,850,W,240);line(c,[[0,850],[W,850]],INK,6);for(let i=0;i<9;i++)line(c,[[i*260-80,1080],[i*220+70,852]],'rgba(40,20,20,.3)',4);
 rr(c,150,180,270,240,10,k==='n'?'#1b2148':'#a6dcf2');line(c,[[285,180],[285,420]],INK,6);line(c,[[150,300],[420,300]],INK,6);poly(c,[[130,165],[200,165],[170,440],[120,440]],'#c2446a');poly(c,[[440,165],[370,165],[400,440],[450,440]],'#c2446a');
 rr(c,640,190,150,180,8,'#fff6dc');el(c,715,262,34,40,'#f3b62c',INK,4);txt(c,'शुभ लाभ',715,342,30,'#b3282d',{st:null});
 if(k==='n'){c.fillStyle='rgba(20,16,60,.22)';c.fillRect(0,0,W,H)}})}
function door(c,x,y,s,open=0,glow=0){c.save();c.translate(x,y);c.scale(s,s);rr(c,-170,-600,340,600,4,'#6b3d22');if(open>0){c.beginPath();c.rect(-145,-575,290,575);fs(c,'#ffdf94');}
 const w=290*(1-open*.75);rr(c,-145,-575,w,575,3,'#2f8a83');for(const q of[-540,-270])rr(c,-145+w*.12,q,w*.76,230,6,'#3ba79e',INK,4);if(open<.1){rr(c,96,-300,30,44,6,'#d9b13b',INK,4);if(glow){for(let i=0;i<3;i++){c.globalAlpha=glow*.16;el(c,0,-290,250+i*70,380+i*70,'#ffd34d',null)}c.globalAlpha=1}}c.restore()}
const SH={tshirt:['#3f8fe0','#e0533d','#3aa39a','#f3b62c'],sheet:['#e8729a','#5f9ee0','#8bbf6a','#e6a23c'],jacket:['#d9772b','#3d5a80','#7a3f55','#4d7c4a'],nighty:['#7fb77e','#e58fb0','#8fb0e5','#eebf5f']};
function shop(k){return bg('shop'+k,c=>{const wl={tshirt:'#dfeaf2',jhumka:'#5a2342',sheet:'#fbe4d0',kitchen:'#ffe98f',jacket:'#d5dfe6',nighty:'#f7dcc4'}[k];c.fillStyle=wl;c.fillRect(0,0,W,H);
 for(let r=0;r<3;r++){rr(c,60,250+r*190,1800,22,4,'#9a6236');for(let i=0;i<10;i++){const x=150+i*180,y=k==='jhumka'?170+r*190:166+r*190;item(c,k,x,y,.8,0,SH[k]?SH[k][(i+r)%4]:undefined)}}
 c.fillStyle='rgba(255,255,255,.12)';c.fillRect(0,0,W,H);c.fillStyle='#8c5a38';c.fillRect(0,820,W,260);line(c,[[0,820],[W,820]],INK,6);
 el(c,960,0,120,34,'#fff3b8');const g=c.createRadialGradient(960,40,20,960,40,900);g.addColorStop(0,'rgba(255,240,180,.35)');g.addColorStop(1,'rgba(40,10,10,.30)');c.fillStyle=g;c.fillRect(0,0,W,H)})}
function sack(c,x,y,s,o={}){c.save();c.translate(x,y);c.scale(s,s);c.rotate(o.rot||0);c.beginPath();c.moveTo(-100,0);c.bezierCurveTo(-128,-50,-116,-120,-84,-140);c.lineTo(84,-140);c.bezierCurveTo(116,-120,128,-50,100,0);c.closePath();fs(c,o.c||'#c9a46c');line(c,[[-60,-70],[60,-70]],'#a37d48',5);txt(c,'JEANS',0,-40,30,'#7a5528',{st:null});if(!o.open)line(c,[[-84,-134],[84,-134]],'#d5303a',9);c.restore()}
function godown(){return bg('god',c=>{c.fillStyle='#4a4550';c.fillRect(0,0,W,H);for(let i=0;i<20;i++)line(c,[[i*100,0],[i*100,800]],'#3e3944',6);rr(c,1380,90,330,190,8,'#f8e3a4');for(let i=1;i<4;i++)line(c,[[1380+i*82,90],[1380+i*82,280]],INK,7);c.fillStyle='#6d5f5a';c.fillRect(0,800,W,280);line(c,[[0,800],[W,800]],INK,6);
 for(let r=0;r<4;r++)for(let i=0;i<5-r;i++)sack(c,150+i*205+r*102,810-r*136,1);for(let r=0;r<3;r++)for(let i=0;i<3-r;i++)sack(c,1420+i*200+r*100,810-r*136,.98);
 c.beginPath();c.moveTo(1380,280);c.lineTo(1710,280);c.lineTo(1250,1080);c.lineTo(620,1080);c.closePath();c.fillStyle='rgba(255,235,170,.12)';c.fill()})}
function page(){return bg('page',c=>{c.fillStyle='#7a4a2e';c.fillRect(0,0,W,H);for(let i=0;i<14;i++){c.globalAlpha=.25;line(c,[[0,i*84+20],[W,i*84+rnd(i)*40]],'#5a331d',6)}c.globalAlpha=1;c.save();c.translate(960,540);c.rotate(-.008);c.globalAlpha=.3;rr(c,-868,-458,1760,950,20,'#000',null);c.globalAlpha=1;rr(c,-880,-476,1760,950,20,'#fff4d6');for(let i=0;i<10;i++)line(c,[[-860,-330+i*84],[860,-330+i*84]],'#c4dbe6',3);line(c,[[-130,-470],[-130,470]],'#eaa0a0',4);for(let i=0;i<12;i++)el(c,-850,-420+i*76,9,9,'#7a4a2e',INK,3);c.restore()})}
function dark(a='#1b1a3a',b='#0b0a18'){return bg('dk'+a,c=>{const g=c.createRadialGradient(960,500,50,960,540,1100);g.addColorStop(0,a);g.addColorStop(1,b);c.fillStyle=g;c.fillRect(0,0,W,H)})}
module.exports={loadImage,WHO,limb,sack,createCanvas,W,H,INK,cl,ease,lerp,back,rnd,rr,el,poly,line,txt,ch,bundle,cart,ALL,phone,hphone,cash,coin,item,street,room,door,shop,sack,godown,page,dark,bg,wheel,fs};
