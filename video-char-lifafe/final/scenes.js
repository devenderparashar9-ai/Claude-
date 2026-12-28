// final jaisa sample: chalta-bolta hero, badalta camera, zinda bazaar
const K=require('../kit');const {cash,W,H,INK,cl,ease,lerp,back,rnd,rr,el,txt,ch,dark,YEL}=K,k3=K.k3;
const EV=[];let NOW=0;const mark=(t,k)=>{if(t>0&&t<=1/30+1e-6)EV.push([+NOW.toFixed(3),k])};
const pop=(t,d=.4,k='pop')=>{mark(t,k);return t<=0?0:back(t/d)};
const cam=(c,z,x,y,f,r=0)=>{const hx=Math.sin(NOW*.9)*3+Math.sin(NOW*2.3)*1.2,hy=Math.sin(NOW*1.2+1)*2.4;x=cl(x+hx,960/z,W-960/z);y=cl(y+hy,540/z,H-540/z);c.save();c.translate(W/2,H/2);c.rotate(r);c.scale(z,z);c.translate(-x,-y);f();c.restore()};
const big=(c,s,x,y,size,col,t,o={})=>{if(t>0)txt(c,s,x,y,size,col,{sc:pop(t,.4,o.k||'pop'),...o})};
// pose keyframe: [t,{la,ra,hy,hp,lean,turn,tilt}] ke beech narm harkat
const P0={la:[-66,-128],ra:[70,-128],hy:.2,hp:0,lean:0,turn:.3,tilt:0};
const pose=(t,A,dn=.34)=>{let p={...P0,...A[0][1]};for(let i=1;i<A.length;i++){const q=cl((t-A[i][0])/dn);if(q<=0)break;const e=1-Math.pow(1-q,3)*(1+q*1.2*(1-q)),n=A[i][1];const o={...p};for(const k in n)o[k]=Array.isArray(n[k])?n[k].map((v,j)=>lerp(p[k][j],v,e)):typeof n[k]==='number'?lerp(p[k],n[k],e):n[k];p=o}return p};
// bolne ke saath sir aur haath ka jhatka
const act=(S,sp,p)=>{const v=S.k(sp),T=NOW;const j=v*(.5+.5*Math.sin(T*9));return{...p,talk:v*(.75+.25*Math.sin(T*23)),vis:cl(.5+.75*Math.sin(T*11.3+Math.sin(T*5)*2)),hp:p.hp+v*.07*Math.sin(T*7.5),hy:p.hy+Math.sin(T*2.1)*.05*(v>.1?1:.4),tilt:p.tilt+Math.sin(T*3.1)*.035*(v>.1?1:.3),ra:[p.ra[0]+j*7,p.ra[1]-j*13],la:[p.la[0]-j*4,p.la[1]-j*7]}};
const R=(c,S,x,y,s,p,o={})=>ch(c,{who:'ravi',x,y,s,t:S.G+1.3,look:2,...act(S,'H',p),...o});
const KK=(c,S,x,y,s,p,o={})=>ch(c,{who:'kaka',x,y,s,t:S.G,look:6,...act(S,'K',p),...o});
const note=s=>c=>{c.rotate(-.1);cash(c,14,-6,s)},env=s=>c=>k3.lif(c,18,-22,s,{thread:1});
const kd=()=>k3.kd();
// bazaar: aate-jaate log aur auto
const PPL=[['w1',300,70,1],['b',1500,-62,-1],['a',2300,-85,-1],['w2',-300,95,1]];
const bazaar=(c,S,ox,a=1,pp=1)=>{c.drawImage(K.road('day'),ox,0);c.save();c.filter='blur(1.6px)';if(pp)PPL.forEach(([w,x,v,f],i)=>{const X=(((x+v*S.G)%2700)+2700)%2700-60;ch(c,{who:w,x:ox+X,y:925,s:1.02,f,t:S.G*.85+i*1.7,walk:1,look:3,mood:'ok'})});c.restore();
 if(a){const X=2050-S.G*470;if(X>-700){c.save();c.translate(ox+X,860+Math.sin(S.G*21)*2);c.fillStyle='rgba(20,8,10,.35)';c.beginPath();c.ellipse(0,186,250,20,0,0,7);c.fill();c.scale(.98,.98);k3.put(c,k3.auto());c.restore()}}};
const V=[];
// 1: chalta hua aata hai, note dikhata hai, phir kareeb se camera mein bolta hai
V[0]=(c,S)=>{const b=S.d*.40;if(S.T<b){const q=S.T/1.9,x=lerp(330,900,cl(q)),w=q<1;cam(c,1.12+S.u*.1,960,590,()=>{bazaar(c,S,-120-S.T*105);R(c,S,x,1050,1.72,pose(S.T,[[0,{ra:[92,-215]}],[.5,{ra:[104,-300],hp:-.05,hy:.1}],[1.15,{ra:[112,-262],la:[-84,-190],hy:.02,turn:.16}]]),{walk:w,mood:'happy',hold:note(.62)})},-.012);big(c,'₹10,000',1420,330,190,YEL,S.T-.42,{sw:36,k:'cash'})}
 else{const t=S.T-b;cam(c,1.95+t*.05,900,455,()=>{bazaar(c,S,-420-t*8,0);R(c,S,880,1130,1.75,pose(t,[[0,{turn:.04,hy:-.02,ra:[86,-262],la:[-80,-150]}],[S.d*.16,{la:[-40,-215],ra:[96,-235],hp:.05}],[S.d*.32,{la:[-112,-262],ra:[112,-292],hp:-.09,lean:-.02}]]),{mood:'happy',hold:note(.5)})},.01);big(c,'मेरा धंधा!',1510,190,150,'#fff',t-S.d*.34,{sw:28,k:'pop'})}};
// 2: mohalla taana maarta hai, sab hanste hain
const LOG=[['a',1130,1.56],['w1',1385,1.46],['b',1610,1.55]];
V[1]=(c,S)=>{const h=S.T-S.d,H1=h>0;const f=()=>{bazaar(c,S,-300,0,0);R(c,S,610,1050,1.68,pose(S.T,[[0,{ra:[96,-235]}],[S.d*.5,{ra:[80,-170],hp:.1,hy:.26}],[S.d+.1,{hy:-.05,hp:.13}]]),{mood:S.T>S.d*.45?'sad':'happy',hold:note(.52),sweat:H1});
  LOG.forEach(([w,x,s],i)=>{const g=H1?Math.abs(Math.sin(h*10+i*1.3)):0;const p=i||H1?pose(S.T,[[0,{}],[S.d+i*.06,{la:[-34,-190],ra:[36,-196]}]]):pose(S.T,[[0,{ra:[70,-150]}],[.15,{ra:[128,-262],lean:.05}],[S.d*.5,{ra:[104,-300],la:[-104,-280],lean:-.03,hp:-.08}],[S.d*.78,{ra:[134,-232],lean:.07}]]);ch(c,{who:w,x,y:1050+(i%2)*16-g*17,s,f:-1,t:S.G+i*.7,look:6,...(i||H1?p:act(S,'G',p)),mood:H1?'shut':'happy',talk:H1?.35+.65*g:i?0:S.k('G'),lean:(p.lean||0)+(H1?Math.sin(h*9+i)*.05:0),hp:H1?-.16:p.hp})})};
 if(S.T<S.d*.46)cam(c,1.75+S.T*.05,1230,520,f,.008);else cam(c,1.16+(S.T-S.d*.46)*.03,980,600,f,-.008);
 if(H1)for(let i=0;i<5;i++){const t=h-i*.15;if(t>0)txt(c,'हा हा!',1010+((i*337)%760),250-((i*91)%110)-t*70,78+(i%3)*24,i%2?YEL:'#fff',{sc:pop(t,.3,'_'),rot:(rnd(i)-.5)*.5})}};
// 3: camera ki taraf mudkar raaz ki baat
V[2]=(c,S)=>{const t=S.T,m=S.d*.46;cam(c,lerp(1.5,2.15,ease((t-m)/.7))+t*.02,900,lerp(520,440,ease((t-m)/.7)),()=>{bazaar(c,S,-520,0);R(c,S,870,1130,1.75,pose(t,[[0,{turn:.3,hy:.34,ra:[84,-190]}],[.12,{ra:[118,-262],hy:.3}],[S.d*.24,{ra:[88,-205],hy:.24}],[m,{turn:.02,hy:-.04,hp:.04,ra:[78,-300],la:[-70,-160]}],[S.d*.74,{ra:[92,-330],hp:-.05,lean:.03}]]),{mood:'happy'})});big(c,'एक तरकीब!',1500,910,136,YEL,t-S.d*.72,{sw:28,k:'pop'})};
// 4: kaka chaar lifafe
V[3]=(c,S)=>{const a=S.d*.30,b=S.d*.60;
 const base=(o={})=>{c.drawImage(kd(),0,0);R(c,S,560,1090,1.7,pose(S.T,[[0,{hy:.3}],[a,{hp:.1,ra:[88,-190]}],[b+.25,{hp:-.06,la:[-92,-215],ra:[96,-225]}]]),{mood:S.T>b?'wow':'ok'});KK(c,S,1330,1080,1.75,pose(S.T,[[0,{ra:[96,-190],hy:.25}],[.2,{ra:[138,-245],lean:.05}],[a,{ra:[104,-215],la:[-90,-205],lean:0}],[b,{ra:[112,-305],hp:-.02,lean:.05}],[S.d*.8,{ra:[126,-255],hp:.09,lean:.08}]]),{f:-1,mood:S.T>b?'mad':'happy',hold:S.T>b?null:null});k3.mez(c);
  for(let i=0;i<4;i++){const t=S.T-.12-i*.17;if(t>0){mark(t,'pop');const q=ease(t/.38),x=lerp(1190,520+i*215,q),y=lerp(700,872,q)-Math.sin(q*Math.PI)*190,l=i===3&&S.T>b;k3.lif(c,x,y-(l?26+Math.sin(S.G*6)*7:0),.52*(l?1.22:1),{n:i+1,rot:(1-q)*3+(rnd(i)-.5)*.12+(l?Math.sin(S.G*15)*.03:0),thread:i===3?1:0})}}};
 if(S.T<a)cam(c,1.22+S.T*.06,980,650,()=>base());else if(S.T<b)cam(c,1.42,lerp(720,860,(S.T-a)/(b-a)),660,()=>base(),-.01);else cam(c,1.75+(S.T-b)*.10,1290,585,()=>base(),.012);
 big(c,'4 लिफ़ाफ़े',945,150,130,YEL,S.T<a?S.T-.75:0,{sw:28});big(c,'कभी मत खोलना!',450,180,118,'#ff7a6b',S.T-S.d*.76,{sw:30,k:'thud'})};
// 5: hero lifafa kaan ke paas hilata hai
V[4]=(c,S)=>{const t=S.T,e=S.d+.12,sh=t>S.d*.86&&t<S.d+1?Math.sin(t*34)*.12:0;const f=()=>{c.drawImage(kd(),0,0);R(c,S,840,1100,1.72,pose(t,[[0,{ra:[92,-215],hp:.09,hy:.24}],[S.d*.32,{ra:[100,-262],hp:-.04,hy:.34,la:[-96,-228]}],[S.d*.6,{ra:[98,-245],hy:.02,turn:.08,la:[-70,-150]}],[S.d*.84,{ra:[122,-330],tilt:-.2,hy:-.16,hp:.03}],[S.d+1.05,{ra:[92,-255],tilt:0,hy:-.02,turn:.03,hp:-.03}]]),{mood:t>S.d+.95?'wow':'sus',hold:c=>{c.rotate(sh);env(.46)(c)}})};
 cam(c,1.42+.42*ease(t/(S.d+1.5)),lerp(900,880,S.u),lerp(560,505,ease(t/3)),f);mark(t-S.d*.88,'rust');mark(t-S.d*.88-.42,'rust');const z=t-S.d-.95;if(z>0){const g=c.createRadialGradient(960,540,200,960,540,1150);g.addColorStop(0,'rgba(20,5,10,0)');g.addColorStop(1,`rgba(20,5,10,${.6*ease(z/.5)})`);c.fillStyle=g;c.fillRect(0,0,W,H)}big(c,'अंदर क्या है?',1480,190,160,YEL,z-.05,{sw:36,k:'thud'})};
module.exports={V,EV,CL:{},clip:{img:null},need:()=>null,now:t=>{NOW=t}};
