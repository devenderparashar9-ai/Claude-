// har line ka apna scene: V[line number]
const K=require('./kit');const {bg,phone,cash,coin,item,W,H,INK,cl,ease,lerp,back,rnd,rr,el,poly,line,txt,ch,dark,fs,RED,GRN,BLU,YEL,road}=K;
const cam=(c,z,x,y,f)=>{x=cl(x,960/z,W-960/z);y=cl(y,540/z,H-540/z);c.save();c.translate(W/2,H/2);c.scale(z,z);c.translate(-x,-y);f();c.restore()};
const EV=[];let NOW=0;const mark=(t,k)=>{if(t>0&&t<=1/30+1e-6)EV.push([+NOW.toFixed(3),k])};
const pop=(t,d=.45,k='pop')=>{mark(t,k);return t<=0?0:back(t/d)};
const big=(c,s,x,y,size,col,t,o={})=>{if(t>0)txt(c,s,x,y,size,col,{sc:pop(t,.45,o.k||'pop'),...o})};
const at=(c,x,y,q,f,r=0)=>{if(q<=0)return;c.save();c.translate(x,y);c.scale(q,q);c.rotate(r);f();c.restore()};
const ray=(c,S,col='rgba(255,255,255,.05)')=>{c.save();c.translate(960,540);c.rotate(S.G*.1);for(let i=0;i<16;i++){c.rotate(Math.PI/8);poly(c,[[0,0],[1400,-120],[1400,120]],col,null)}c.restore()};
// asli video: CL[line]=[[shuru,ant(line ka hissa),clip,offset sec]]
const fsx=require('fs'),FD=__dirname+'/clips/f',NF=fsx.existsSync(FD)?Object.fromEntries(fsx.readdirSync(FD).map(k=>[k,fsx.readdirSync(FD+'/'+k).length])):{};
const clip={img:null},CL={11:[[0,.44,'mandi',0]]};
const need=(n,T,D,l)=>{const d=l.dur+.12;for(const[a,b,k,o]of CL[n]||[])if(T>=a*d&&T<b*d&&NF[k])return`${k}/${String(Math.min(NF[k],1+Math.floor((T-a*d+o)*30+1e-4))).padStart(4,'0')}.jpg`;return null};
const wv=(S,a=10,b=3)=>Math.sin(S.T*b)*a;
const R=(c,S,x,y,s,o={})=>ch(c,{who:'ravi',x,y,s,t:S.G+1.3,talk:S.k('H'),look:6,...o});
const KK=(c,S,x,y,s,o={})=>ch(c,{who:'kaka',x,y,s,t:S.G,talk:S.k('K'),look:6,...o});
const note=s=>c=>{c.rotate(-.1);cash(c,14,-6,s)};
// lifafa: beech (x,y); o:{amt,lab,thread 0..1,col,peek}
function lif(c,x,y,s,o={}){if(K.k3)return K.k3.lif(c,x,y,s,o);c.save();c.translate(x,y);c.scale(s,s);if(o.rot)c.rotate(o.rot);
 c.globalAlpha=.25;rr(c,-158,-92,330,216,12,'#000',null);c.globalAlpha=1;
 if(o.peek)for(let i=0;i<3;i++)rr(c,-120+i*14,-100-o.peek*62-i*7,220,130,6,i%2?'#8fc3a0':'#a9d8b6',INK,4);
 rr(c,-165,-105,330,210,10,o.col||'#e9c68b',INK,7);poly(c,[[-160,-100],[160,-100],[0,8]],o.fl||'#dcb272',INK,6);
 if(o.lab)txt(c,o.lab,0,52,o.ls||58,INK,{st:null});
 if(o.n){el(c,-128,-70,34,34,'#fff6dc',INK,5);txt(c,o.n,-128,-66,44,INK,{st:null})}
 if(o.thread){const q=o.thread;for(const[a,b]of[[[-168,-8],[168,-8]],[[0,-108],[0,108]]]){const e=[lerp(a[0],b[0],q),lerp(a[1],b[1],q)];line(c,[a,e],INK,17);line(c,[a,e],RED,10)}
  if(q>=1){for(const k of[-1,1]){c.beginPath();c.moveTo(0,-8);c.bezierCurveTo(k*70,-70,k*90,10,0,-8);fs(c,null,INK,15);c.beginPath();c.moveTo(0,-8);c.bezierCurveTo(k*70,-70,k*90,10,0,-8);fs(c,null,RED,9)}el(c,0,-8,14,13,RED,INK,5)}}
 c.restore()}
// kaka ki purani kapde ki dukaan
const TH=['#c2446a','#2f7fd1','#e8a13a','#3aa39a','#8e5bb0','#d9603b','#6f9e4e','#e7d6b0'];
const kdukan=()=>K.k3?K.k3.kd():bg('kd',c=>{c.fillStyle='#d9b583';c.fillRect(0,0,W,H);rr(c,30,90,1860,690,8,'#7a4c30');rr(c,50,110,1820,650,4,'#4c2f20',null);
 for(let r=0;r<4;r++){for(let i=0;i<9;i++)for(let q=0;q<4;q++)rr(c,78+i*200+rnd(i+r*9+q)*10,232+r*160-q*27,172,27,10,TH[(i*3+r*2+q)%8],INK,3);rr(c,40,260+r*160,1840,18,3,'#a86f45',INK,4)}
 c.fillStyle='rgba(50,22,12,.30)';c.fillRect(0,0,W,780);rr(c,610,28,700,120,14,'#8a2f1d');txt(c,'काका वस्त्र भंडार',960,92,82,'#ffe9a8',{st:null});
 c.fillStyle='#a87950';c.fillRect(0,780,W,300);line(c,[[0,780],[W,780]],INK,6);for(let i=0;i<13;i++)line(c,[[i*200-200,1080],[i*165-20,784]],'rgba(60,30,20,.25)',4);
 const h=c.createRadialGradient(960,160,20,960,240,1250);h.addColorStop(0,'rgba(255,232,165,.40)');h.addColorStop(1,'rgba(40,14,16,.48)');c.fillStyle=h;c.fillRect(0,0,W,H)});
const mez=c=>{if(K.k3)return K.k3.mez(c);rr(c,420,860,1080,44,10,'#e3b67c');rr(c,450,904,1020,220,6,'#7a4a2e');rr(c,1190,770,230,92,8,'#5b3a24');rr(c,1206,788,198,30,5,'#8c5a38',INK,4);el(c,1305,840,11,11,'#d9b13b',INK,4)};
const kd=(c,S,z,x,y,o={})=>cam(c,z,x,y,()=>{c.drawImage(kdukan(),0,0);R(c,S,560,1090,1.7,o.r||{});KK(c,S,1330,1080,1.75,{f:-1,...o.k});mez(c);if(o.top)o.top()});
// mohalla
const moh=(c,S,o={})=>{c.drawImage(road('day'),-260,0)};
const LOG=[['a',1180,1.5],['w1',1420,1.42],['b',1640,1.5],['w2',1830,1.4]];
const log=(c,S,o={})=>LOG.forEach(([w,x,s],i)=>ch(c,{who:w,x,y:1035+(i%2)*22,s,f:-1,t:S.G+i*.7,mood:'happy',look:6,...(o.f?o.f(i):{})}));
const V=[];
V[0]=(c,S)=>{const a=S.d*.25,b=S.d*.53;
 if(S.T<a){c.drawImage(dark('#1f6b4a','#06180f'),0,0);ray(c,S);const p=pop(S.T+.03,.4,'cash');for(let i=0;i<4;i++){const q=ease((S.T-.05-i*.09)/.35);cash(c,510+i*300,860+(1-q)*500,1.9,(i-1.5)*.06)}at(c,960,410,.25+.75*Math.max(p,0)+S.T*.03,()=>txt(c,'₹10,000',0,0,400,YEL,{sw:60}))}
 else if(S.T<b){const t=S.T-a;c.drawImage(dark('#3a2a66','#0d0820'),0,0);ray(c,S);phone(c,600,560,1.42*pop(t,.4),{rot:-.08+Math.sin(S.G*2)*.02,bg:'#a9dcf5',draw:c=>{el(c,0,-60,72,72,'#fff',INK,6);poly(c,[[-22,-98],[-22,-22],[44,-60]],RED,INK,5);rr(c,-96,80,192,54,14,YEL,INK,5);txt(c,'NEW',0,110,42,INK,{st:null})}});
  big(c,'ढंग का फ़ोन भी',1330,400,150,'#fff',t-.25,{sw:30});big(c,'नहीं आता!',1330,610,210,'#ff7a6b',t-S.d*.14,{sw:38,k:'thud'})}
 else{const t=S.T-b,x=lerp(-150,760,ease(t/1.7));cam(c,1.1+t*.03,860,600,()=>{moh(c,S);R(c,S,x,1035,1.75,{walk:t<1.7,mood:'happy',ra:[96,-250+wv(S,8,5)],hold:note(.62)})});big(c,'नाम: रवि',1430,260,130,'#fff',t-.5,{sw:28});big(c,'जेब में: ₹10,000',1400,430,118,YEL,t-1.1,{sw:26,k:'cash'})}};
V[1]=(c,S)=>{const h=S.T>S.d;cam(c,1.1+S.u*.03,960,600,()=>{moh(c,S);R(c,S,640,1035,1.65,{mood:h||S.T>S.d*.5?'sad':'ok',ra:[84,-205],hold:note(.55),sweat:h});
  log(c,S,{f:i=>h?{talk:.35+.65*Math.abs(Math.sin(S.T*13+i*1.7)),mood:'shut',tilt:-.13+Math.sin(S.T*11+i)*.07,y:1035+(i%2)*22-Math.abs(Math.sin(S.T*10+i))*16,ra:[60,-190],la:[-40,-180]}:i?{}:{talk:S.k('G'),ra:[116,-250+wv(S,16,7)]}})});
 if(!h&&S.T>S.d*.5){const t=S.T-S.d*.52;at(c,1010,140,pop(t),()=>{rr(c,-400,-100,800,200,18,'#8e2140',INK,10);txt(c,'रवि ट्रेड…',0,12,130,'#ffe9a8',{st:null})},t>.9?-.07*ease((t-.9)/.2):0)}
 if(h)for(let i=0;i<7;i++){const t=S.T-S.d-i*.16;if(t>0)txt(c,'हा हा!',1010+((i*337)%800),330-((i*91)%130)-t*90,70+(i%3)*26,i%2?YEL:'#fff',{sc:pop(t,.3,'_'),rot:(rnd(i)-.5)*.5})}};
V[2]=(c,S)=>{const t=S.T-S.d*.44;if(t<0)cam(c,1.3-S.T*.05,1260,620,()=>{moh(c,S);log(c,S,{f:i=>({talk:.3+.7*Math.abs(Math.sin(S.T*13+i*1.7)),mood:'shut',tilt:Math.sin(S.T*11+i)*.09,ra:[60,-190]})})});
 else{cam(c,1.7+t*.12,1180,610,()=>{c.drawImage(kdukan(),0,0);KK(c,S,1230,1080,1.75,{f:-1,mood:'sus'});mez(c)});c.fillStyle='rgba(10,5,20,.22)';c.fillRect(0,0,W,H);big(c,'ये नहीं हँसे…',480,300,140,YEL,t-.35,{sw:30,k:'thud'})}};
V[3]=(c,S)=>{kd(c,S,1.22+S.u*.12,1000,600,{r:{mood:'sad',ra:[88,-205],hold:note(.55)},k:{mood:S.T>S.d*.35?'sus':'happy',ra:[110,-235+wv(S)]}});big(c,'ख़र्च कैसे करेगा?',960,105,138,'#fff',S.T-S.d*.62,{sw:30})};
V[4]=(c,S)=>{const q=S.T-S.d*.42;kd(c,S,1.4,740,610,{r:{mood:'happy',ra:[100,-280+wv(S,14,8)],la:[-92,-240+wv(S,12,7)],hold:note(.55)}});if(q>0)for(let i=0;i<9;i++){const t=q-i*.07;if(t>0)item(c,'tshirt',1130+(i%3)*250,900-Math.floor(i/3)*200+(1-ease(t/.3))*-700,1.25,(rnd(i)-.5)*.25,TH[i%7])}big(c,'पूरे का माल!',1380,110,150,YEL,q-.3,{sw:32})};
V[5]=(c,S)=>{const t=S.T-S.d*.3;if(t<0)kd(c,S,1.75,1330,600,{k:{mood:'sus',ra:[112,-225]}});
 else{const g=c.createLinearGradient(0,0,0,H);g.addColorStop(0,'#f3a45e');g.addColorStop(1,'#f8dca4');c.fillStyle=g;c.fillRect(0,0,W,H);const sk=ease(t/2.2),wy=640;c.save();c.translate(960,wy+40+sk*330);c.rotate(.08+sk*.2);if(!K.k3)poly(c,[[-420,-60],[420,-60],[300,110],[-300,110]],'#8c5a38',INK,9);for(let i=0;i<8;i++)item(c,'tshirt',-260+(i%4)*170,-125-Math.floor(i/4)*110,.85,(rnd(i)-.5)*.3,TH[i%7]);R(c,S,0,-40,1.25,{mood:'wow',sweat:1,la:[-90,-250+wv(S,20,14)],ra:[90,-250-wv(S,20,14)]});if(K.k3)c.drawImage(K.k3.crate().v,-450,-95,900,240);c.restore();
  for(let r=0;r<3;r++){c.beginPath();c.moveTo(0,H);for(let x=0;x<=W;x+=40)c.lineTo(x,wy+70+r*110+Math.sin(x*.009+S.G*(2.2+r*.5)+r*2)*26);c.lineTo(W,H);c.closePath();fs(c,['rgba(47,127,160,.80)','rgba(35,102,140,.88)','#1d5478'][r],K.k3?'rgba(210,240,250,.55)':INK,K.k3?5:6)}
  big(c,'यहीं डूबता है!',960,170,170,'#fff',t-.35,{sw:36,k:'thud'})}};
const XP=[330,750,1170,1590];
const stol=(c,S)=>{if(K.k3){K.k3.stol(c,S);ray(c,S,'rgba(255,220,150,.04)');return}c.drawImage(dark('#8a4b26','#2a1208'),0,0);ray(c,S,'rgba(255,220,150,.05)');c.fillStyle='#b57a48';c.fillRect(0,800,W,290);line(c,[[0,800],[W,800]],INK,8);for(let i=0;i<5;i++)line(c,[[0,850+i*56],[W,850+i*56+rnd(i)*12]],'rgba(70,35,15,.35)',4)};
V[6]=(c,S)=>{const t=S.T-S.d*.42;if(t<0)kd(c,S,1.45+S.T*.08,1240,680,{k:{mood:'happy',ra:[60,-150+wv(S,10,6)]},r:{mood:'ok'}});else{stol(c,S);XP.forEach((x,i)=>{const p=t-i*.22;mark(p,'pop');const q=ease(p/.35);if(p>0)lif(c,lerp(1900,x,q),lerp(-200,700,q),1.12,{n:i+1,rot:(1-q)*2+(rnd(i)-.5)*.08})});big(c,'4 लिफ़ाफ़े',960,230,190,YEL,t-.95,{sw:38,k:'thud'})}};
const DAT=[['माल','₹6,000',GRN],['पैकिंग + भाड़ा','₹1,500',BLU],['ग्राहक लाना','₹500','#a8501c'],['???','₹2,000',RED]];
const four=(c,S,sh,act,o={})=>{stol(c,S);XP.forEach((x,i)=>{const t=sh[i],on=act===i,s=1.12*(on?1.14+.02*Math.sin(S.G*5):1);
  const pk=t>0?(1-ease((t-.35)/.35)):0;lif(c,x,700,s,{n:i+1,lab:t>0?DAT[i][0]:'',ls:i===1?46:i===2?54:62,peek:t>0&&i<3?pk+.35:0,thread:i===3?o.th||0:0,rot:(rnd(i)-.5)*.06});
  if(i<3||o.amt4)at(c,x,430,pop(t-.35-(i==3?0:o.dl||0),.4,'cash'),()=>{rr(c,-190,-72,380,144,26,DAT[i][2],INK,9);txt(c,DAT[i][1],0,8,108,'#fff',{st:null})},(rnd(i+4)-.5)*.08)})};
V[7]=(c,S)=>{const a=S.d*.06,b=S.d*.47;four(c,S,[S.T-a,S.T-b,-1,-1],S.T<b?0:1,{dl:.45});big(c,'₹10,000 का बँटवारा',960,170,130,'#fff',S.T-.1,{sw:24})};
V[8]=(c,S)=>{const a=S.d*.02,b=S.d*.5,th=ease((S.T-S.d*.74)/(S.d*.2));mark(S.T-S.d*.74,'pencil');mark(S.T-S.d*.94,'thud');const z=ease((S.T-b)/.8);cam(c,1+z*.75,lerp(960,1560,z),lerp(540,640,z),()=>four(c,S,[9,9,S.T-a,-1],S.T<b?2:3,{th,dl:.7}));if(S.T<b)big(c,'₹10,000 का बँटवारा',960,170,130,'#fff',9,{sw:24})};
V[9]=(c,S)=>{const t=S.T-S.d*.42;kd(c,S,t<0?1.5:1.72,t<0?1180:1240,610,{k:{mood:t<0?'ok':'mad',ra:[112,-245+wv(S,t>0?14:5,t>0?7:3)],hold:c=>{c.scale(-1,1);lif(c,-20,-20,.42,{thread:1})}},r:{}});at(c,440,190,pop(S.T-S.d*.12,.4,'cash'),()=>{rr(c,-260,-95,520,190,28,YEL,INK,10);txt(c,'₹2,000',0,10,150,INK,{st:null})},-.04);big(c,'खोलना मत!',480,925,170,'#ff7a6b',S.T-S.d*.74,{sw:32,k:'thud'})};
V[10]=(c,S)=>{kd(c,S,1.45,700,600,{r:{mood:'sus',ra:[106,-250],hold:c=>lif(c,22,-20,.42,{thread:1}),tilt:.06}});for(let i=0;i<3;i++)big(c,'?',1230+i*220,300-(i%2)*70,280+i*30,YEL,S.T-S.d*.45-i*.16,{sw:44,rot:-.15+i*.15})};
V[11]=(c,S)=>{const a=S.d*.44;if(S.T<a&&clip.img){const z=1.02+S.T*.015;c.drawImage(clip.img,960-960*z,540-540*z,W*z,H*z);at(c,1420,900,pop(S.T-.5,.45,'thud'),()=>{rr(c,-400,-95,800,190,28,'#8e2140',INK,10);txt(c,'20 दिन बाद…',0,12,136,YEL,{st:null})},-.03)}
 else{const t=S.T-a;cam(c,1.1+t*.03,960,560,()=>{c.drawImage(dark('#48506e','#12141f'),0,0);c.fillStyle='#3a3340';c.fillRect(0,860,W,300);line(c,[[0,860],[W,860]],INK,6);for(let i=0;i<18;i++){const k=i%6,r=Math.floor(i/6),x=930+k*148,left=(k+r)%2;if(left||t<.5+i*.04)item(c,'tshirt',x,800-r*170,.92,0,TH[(i*3)%7]);}R(c,S,500,1050,1.8,{mood:'sad',sweat:1,la:[-40,-260],ra:[62,-130]})});big(c,'आधा माल, अटका!',1300,170,140,'#ff7a6b',t-S.d*.28,{sw:32,k:'thud'})}};
V[12]=(c,S)=>{const t=S.T-S.d*.5;c.drawImage(dark('#5a1626','#0c0306'),0,0);ray(c,S,'rgba(255,200,120,.045)');const g=c.createRadialGradient(960,560,30,960,560,620);g.addColorStop(0,`rgba(255,215,120,${.25+.4*ease(t/2)})`);g.addColorStop(1,'rgba(255,200,90,0)');c.fillStyle=g;c.fillRect(0,0,W,H);
 const z=1.5+S.u*.5,q=ease((S.T-S.d*.72)/.9);if(q>0){c.save();c.translate(960,590);c.scale(z,z);c.rotate(-.05);rr(c,-110,-105-q*105,220,190,4,'#fff6dc',INK,5);txt(c,'रवि बेटा,',0,-172-(q-1)*105,40,'#8e2140',{st:null,f:'Kalam'});for(let i=0;i<2;i++)line(c,[[-80,-136-(q-1)*105+i*20],[70-i*40,-136-(q-1)*105+i*20]],'#6b6470',4);c.restore()}
 lif(c,960,590,z,{thread:1,rot:Math.sin(S.G*(t>0?16:2))*(t>0&&q<=0?.02:.008)-.02});big(c,'अंदर क्या था?',960,960,170,YEL,S.T-S.d*.82,{sw:36,k:'thud'});const e=ease((S.T-S.D+.5)/.45);if(e>0){c.fillStyle=`rgba(0,0,0,${e})`;c.fillRect(0,0,W,H)}};
module.exports={V,EV,CL,clip,need,now:t=>{NOW=t}};
