// har line ka apna scene: V[line number]
const K=require('./kit');const {W,H,INK,cl,ease,lerp,back,rnd,rr,el,poly,line,txt,ch,dark,fs,RED,GRN,BLU,YEL,BC,road,shoe,box,shop,counter,shopFront}=K;
const cam=(c,z,x,y,f)=>{x=cl(x,960/z,W-960/z);y=cl(y,540/z,H-540/z);c.save();c.translate(W/2,H/2);c.scale(z,z);c.translate(-x,-y);f();c.restore()};
const EV=[];let NOW=0;const mark=(t,k)=>{if(t>0&&t<=1/30+1e-6)EV.push([+NOW.toFixed(3),k])};
const pop=(t,d=.45,k='pop')=>{mark(t,k);return t<=0?0:back(t/d)};
const big=(c,s,x,y,size,col,t,o={})=>{if(t>0)txt(c,s,x,y,size,col,{sc:pop(t,.45,o.k||'pop'),...o})};
const at=(c,x,y,q,f,r=0)=>{if(q<=0)return;c.save();c.translate(x,y);c.scale(q,q);c.rotate(r);f();c.restore()};
const card=(c,x,y,w,h,col,t,rows,o={})=>at(c,x,y,pop(t,.45,o.k),()=>{rr(c,-w/2,-h/2,w,h,26,col,INK,8);rows.forEach(r=>txt(c,r[0],0,r[1],r[2],r[3]||'#fff',{st:null}))},o.rot||0);
const ray=(c,S,col='rgba(255,255,255,.05)')=>{c.save();c.translate(960,540);c.rotate(S.G*.1);for(let i=0;i<16;i++){c.rotate(Math.PI/8);poly(c,[[0,0],[1400,-120],[1400,120]],col,null)}c.restore()};
// asli video ke frame: need() batata hai kaun sa frame chahiye
const clip={img:null},NF=require('fs').existsSync(__dirname+'/clips/f')?Object.fromEntries(['make','mandi','gali'].map(k=>[k,require('fs').readdirSync(__dirname+'/clips/f/'+k).length])):{};
const fr=(k,t)=>`${k}/${String(Math.min(NF[k],1+Math.floor(t*30+1e-4))).padStart(4,'0')}.jpg`;
const A4=.27,B4=.62;
const need=(n,T,D,l)=>{const d=l.dur+.12;if(n===4){if(T<d*A4)return fr('make',T);if(T<d*B4)return fr('mandi',T-d*A4)}if(n===8)return fr('gali',T);return null};
const real=(c,z=1)=>{if(clip.img)c.drawImage(clip.img,960-960*z,540-540*z,W*z,H*z)};
// dukaan ke andar. grahak baayein, bittu counter ke peechhe
const inside=(c,S,o={})=>{c.drawImage(shop(),0,0);ch(c,{who:'bittu',x:1420,y:1060,s:1.55,f:-1,t:S.G+1.3,mood:o.bm||'ok',talk:o.bt||0,ra:o.bra||[78,-190],la:o.bla,look:6,lookY:o.bl||0,tilt:o.btl||0,hold:o.bh,sweat:o.sweat});counter(c,1440,870,700)};
const V=[];
V[0]=(c,S)=>{const s=S.T-S.d*.74;cam(c,1.02+S.u*.07,900,560,()=>{inside(c,S,{bm:s>0?'sad':'ok',bl:s>0?4:0});
  const g=['a','w1','b'];g.forEach((w,i)=>{const t=S.T-S.d*.3-i*.22,x=lerp(-160,[760,520,290][i],ease(t/1.1));if(t>0)ch(c,{who:w,x,y:1070,s:1.5,t:S.G+i,walk:t<1.1,mood:s>0?'sad':'happy',look:6})})});
 if(s<=0)big(c,'300 जोड़ी जूते',960,130,130,'#fff',S.T-S.d*.1,{sw:30});if(s>0){const k=1+(1-ease(s/.22))*1.6;mark(s,'thud');at(c,960,185,k,()=>{rr(c,-430,-115,860,230,30,RED,INK,10);txt(c,'बिक्री: ₹0',0,12,190,'#fff',{sw:26})},-.04)}};
V[1]=(c,S)=>cam(c,1.75+S.u*.05,760,560,()=>{inside(c,S);ch(c,{who:'a',x:700,y:1075,s:1.6,t:S.G,talk:S.k('G'),mood:'happy',look:6,ra:[100,-215+Math.sin(S.T*5)*8]});big(c,'8 नंबर?',1040,430,110,YEL,S.T-S.d*.35,{sw:26})});
V[2]=(c,S)=>cam(c,1.75+S.u*.08,1330,560,()=>{inside(c,S,{bm:'sad',bt:S.k('T'),bl:4,btl:.07,bra:[96,-215],sweat:1,bh:c=>{c.scale(-1,1);c.rotate(-.05);box(c,-14,18,.62,6,BC[0])}});if(S.T>S.d*.5)big(c,'ख़त्म!',1010,430,130,'#ff6b5e',S.T-S.d*.5,{sw:28})});
V[3]=(c,S)=>{const q=ease((S.T-S.d*.42)/1.4);cam(c,1.32-S.u*.2,1010,620,()=>{c.drawImage(road('dawn'),-200,0);shopFront(c,1060,868,1.02,q);
  ch(c,{who:'bittu',x:560,y:990,s:1.3,t:S.G,mood:'happy',ra:q>.1?[74,-335+Math.sin(S.T*9)*16]:[62,-130]});
  if(q>.6)for(let i=0;i<46;i++){const t=S.T-S.d*.42-.9,x=1060+(rnd(i)-.5)*900,y=80+rnd(i+90)*200+t*(170+rnd(i+7)*160);if(y<990){c.save();c.translate(x+Math.sin(t*3+i)*18,y);c.rotate(t*4+i);c.fillStyle=BC[i%6];c.fillRect(-9,-6,18,12);c.restore()}}});
 big(c,'ये है बिट्टू',290,110,96,'#fff',S.T-.1,{sw:26});card(c,1590,980,560,150,BLU,S.T-S.d*.25,[['20 दिन पहले',10,92,YEL]],{rot:.03})};
V[4]=(c,S)=>{const a=S.d*A4,b=S.d*B4;if(S.T<a){real(c,1.02+S.T*.02);card(c,1480,900,640,150,GRN,S.T-.35,[['सस्ता माल',10,100]],{rot:-.03})}
 else if(S.T<b){const t=S.T-a;real(c,1.02+t*.02);if(t<.12){c.fillStyle=`rgba(255,243,208,${.5*(1-t/.12)})`;c.fillRect(0,0,W,H)}at(c,1440,800,pop(t-.55,.45,'cash'),()=>{rr(c,-330,-160,660,320,34,'#fff1d2',INK,10);txt(c,'मंडी में',0,-88,76,INK,{st:null});txt(c,'₹250',0,58,190,GRN,{st:null})},.03)}
 else{const t=S.T-b;c.drawImage(dark('#7a2440','#1d0710'),0,0);ray(c,S);const p=pop(t,.5);shoe(c,560,650+Math.sin(S.G*2.4)*12,3.5*p,'#d5303a',-.1+Math.sin(S.G*1.6)*.03);
  card(c,1420,300,560,210,GRN,t-.12,[['मंडी ₹250',12,110]]);poly(c,[[1390,430],[1450,430],[1450,490],[1490,490],[1420,560],[1350,490],[1390,490]],YEL,INK,6);
  at(c,1420,745,pop(t-S.d*.17,.45,'cash'),()=>{rr(c,-370,-160,740,320,34,YEL,INK,11);txt(c,'बाज़ार में',0,-90,76,INK,{st:null});txt(c,'₹600',0,56,205,RED,{st:null})},-.03)}};
// 6 number, har number ke 10 dibbe (1 dibba = 5 jodi)
const NUM=[6,7,8,9,10,11],LEFT=[9,6,0,0,6,10];
const cols=(c,S,left,o={})=>{c.drawImage(dark('#1f5a52','#08201d'),0,0);ray(c,S);c.fillStyle='#6a4a35';c.fillRect(0,905,W,200);line(c,[[0,905],[W,905]],INK,7);
 NUM.forEach((n,i)=>{const x=310+i*260,L=left(i);for(let r=0;r<10;r++){const v=cl(L-r);if(v<=0)continue;const f=1-v;c.save();c.globalAlpha=v;c.translate(0,-f*70);box(c,x+(r%2?5:-4),903-r*52,1.42*(1),n,BC[i]);c.restore()}
  const hot=o.hot&&o.hot(i),p=hot?1+.07*Math.sin(S.T*8):1;at(c,x,985,p,()=>{el(c,0,0,60,54,hot||'#fff1d2',INK,7);txt(c,String(n),0,6,72,hot?'#fff':INK,{st:null})})})};
V[5]=(c,S)=>{const t0=S.d*.36;if(S.T<t0){cam(c,1.55+S.T*.1,1250,560,()=>inside(c,S,{bm:'sus',bra:[62,-300],btl:.08}));big(c,'गड़बड़ कहाँ?',560,300,140,YEL,S.T-.15,{sw:30})}
 else{const t=S.T-t0;cols(c,S,i=>cl((t-.1-i*.12)/.9)*10);NUM.forEach((n,i)=>mark(t-.1-i*.12,'pop'));big(c,'हर नंबर के बराबर डिब्बे',960,170,126,'#fff',t-S.d*.25,{sw:28})}};
V[6]=(c,S)=>{const q=ease(S.T/(S.d*.36)),z=S.T>S.d*.5;cols(c,S,i=>lerp(10,LEFT[i],q),{hot:i=>z?(i===0||i===5?RED:null):(i===2||i===3?GRN:null)});
 if(q>.95)for(const i of[2,3])at(c,310+i*260,760,pop(S.T-S.d*.35,.45,'thud'),()=>{txt(c,'ख़त्म',0,0,96,'#ff7a6b',{sw:22})},-.12);
 if(z){for(const i of[0,5]){const x=310+i*260,y=i?390:440;c.globalAlpha=.75;for(let k=1;k<4;k++)line(c,[[x-100,y+k*24],[x-100+k*28,y]],'#f1ece4',3);c.globalAlpha=1}big(c,'6 और 11: आज भी वहीं!',960,170,126,YEL,S.T-S.d*.6,{sw:28})}else big(c,'8 और 9: पहले हफ़्ते में साफ़',960,170,118,'#fff',S.T-.15,{sw:28})};
V[7]=(c,S)=>{const p=ease((S.T-S.d*.5)/.6);cam(c,lerp(1.12,1.55,p)+S.u*.03,lerp(960,690,p),lerp(560,540,p),()=>{c.drawImage(shop(),0,0);ch(c,{who:'bittu',x:1400,y:1060,s:1.6,f:-1,t:S.G+1.3,mood:S.T>S.d*.55?'wow':'sad',look:6});
  ch(c,{who:'bua',x:600,y:1060,s:1.6,t:S.G,talk:S.k('U'),mood:S.T>S.d*.8?'happy':'sus',look:6,ra:[98,-240+Math.sin(S.T*3)*14],hold:c=>{c.rotate(-.08);box(c,20,16,.72,11,BC[2])}})});
 const t=S.T-S.d*.24;if(t>0&&p<.4)big(c,'जूते नहीं ख़रीदे...',960,130,120,'#fff',t,{sw:28});big(c,'डिब्बे ख़रीदे हैं!',1390,250,130,YEL,S.T-S.d*.68,{sw:30,k:'thud'})};
V[8]=(c,S)=>{real(c,1);const x=lerp(-260,820,cl(S.T/(S.d*.72))),w=S.T<S.d*.72;const g=c.createLinearGradient(0,760,0,1080);g.addColorStop(0,'rgba(20,10,10,0)');g.addColorStop(1,'rgba(20,10,10,.35)');c.fillStyle=g;c.fillRect(0,0,W,H);
 ch(c,{who:'bua',x:x+230,y:1035,s:1.35,walk:w,t:S.G,mood:'happy',ra:w?null:[104,-255]});ch(c,{who:'bittu',x,y:1040,s:1.4,walk:w,t:S.G+.4,mood:w?'happy':'wow'});
 card(c,1420,170,820,170,'#8e2140',S.T-S.d*.4,[['जूतों की असली मंडी',12,100,YEL]],{rot:.02});
 const f=S.T-(S.D-.7);if(f>0){c.fillStyle=`rgba(0,0,0,${cl(f/.6)})`;c.fillRect(0,0,W,H)}};
module.exports={V,EV,clip,need,now:t=>{NOW=t}};
