// asli 3D characters aur saamaan (three.js). 2D rig wale hi naap: pair y=0, kandha 272, 1 unit = 1 px
import * as T from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),V3=(x,y,z=0)=>new T.Vector3(x,y,z);
const BW=2048,BH=2048,gl=new T.WebGLRenderer({antialias:true,alpha:true,preserveDrawingBuffer:true});
gl.setPixelRatio(1);gl.setSize(BW,BH,false);gl.setClearColor(0,0);gl.toneMapping=T.ACESFilmicToneMapping;gl.toneMappingExposure=1.0;gl.shadowMap.enabled=true;gl.shadowMap.type=T.PCFSoftShadowMap;gl.setScissorTest(true);
const ENV=new T.PMREMGenerator(gl).fromScene(new RoomEnvironment(),.04).texture;
function mkScene(size=560,cy=230){const s=new T.Scene();s.environment=ENV;s.environmentIntensity=.42;
 const k=new T.DirectionalLight('#fff0d8',2.15);k.castShadow=true;k.shadow.mapSize.set(1024,1024);k.shadow.radius=5;k.shadow.normalBias=1.2;k.shadow.bias=-.0006;Object.assign(k.shadow.camera,{left:-size,right:size,top:size,bottom:-size,near:10,far:4000});k.target.position.set(0,cy,0);
 const r=new T.DirectionalLight('#9fc4ff',1.5);s.add(k,k.target,r,new T.HemisphereLight('#fff6e8','#8a5a48',.4));s.userData={k,r,cy};return s}
const lights=(s,f=1)=>{const{k,r,cy}=s.userData;k.position.set(-420*f,cy+620,760);r.position.set(520*f,cy+260,-520)};
// kapde ki bunaai
const weave=(()=>{const c=document.createElement('canvas');c.width=c.height=64;const x=c.getContext('2d');x.fillStyle='#808080';x.fillRect(0,0,64,64);for(let i=0;i<64;i+=4)for(let j=0;j<64;j+=4){x.fillStyle=(i+j)/4%2?'#9a9a9a':'#666';x.fillRect(i,j,3,3)}const t=new T.CanvasTexture(c);t.wrapS=t.wrapT=T.RepeatWrapping;t.repeat.set(16,16);return t})();
const M={},mat=(c,r=.6,o={})=>M[c+r+JSON.stringify(o)]||(M[c+r+JSON.stringify(o)]=new T.MeshPhysicalMaterial({color:c,roughness:r,...o}));
const skin=c=>mat(c,.48,{sheen:.6,sheenColor:'#ff9a70',sheenRoughness:.5,clearcoat:.12,clearcoatRoughness:.5});
const cloth=c=>{const k='cl'+c;if(!M[k])M[k]=new T.MeshPhysicalMaterial({color:c,roughness:.86,bumpMap:weave,bumpScale:.8,sheen:.12,sheenRoughness:.7,sheenColor:'#ffffff',side:T.DoubleSide});return M[k]};
const hairM=c=>mat(c,.42,{clearcoat:.25,clearcoatRoughness:.4});
const mesh=(g,m,p,s,r)=>{const o=new T.Mesh(g,m);o.castShadow=o.receiveShadow=true;if(p)o.position.set(...p);if(s)o.scale.set(...s);if(r)o.rotation.set(...r);return o};
const SPH=new T.SphereGeometry(1,40,28),sp=(m,p,s,r)=>mesh(SPH,m,p,typeof s==='number'?[s,s,s]:s,r);
const cap=(m,r,l,p,rot)=>mesh(new T.CapsuleGeometry(r,l,8,18),m,p,null,rot);
const tube=(pts,r,m,seg=26)=>mesh(new T.TubeGeometry(new T.CatmullRomCurve3(pts),seg,r,14),m);
const lathe=(P,m,sz=.74)=>{const g=new T.LatheGeometry(new T.CatmullRomCurve3(P.map(p=>V3(p[0],p[1]))).getPoints(40).map(p=>new T.Vector2(Math.max(0,p.x),p.y)),56);g.scale(1,1,sz);g.computeVertexNormals();return mesh(g,m)};
// sharir par lipti patti (pallu, gamchha): path=[[kon,y]], half-chaudai
const wrap=(rad,path,w,m,sz=.74,off=3.5)=>{const C=new T.CatmullRomCurve3(path.map(p=>V3(p[0]*100,p[1]))),N=60,Q=8,pos=[],idx=[];for(let i=0;i<=N;i++){const p=C.getPoint(i/N),t=C.getTangent(i/N),a=Math.atan2(t.y,t.x);for(let j=0;j<=Q;j++){const u=(j/Q*2-1)*w,x=p.x-Math.sin(a)*u,y=p.y+Math.cos(a)*u,r=rad(y)+off+Math.cos(j/Q*Math.PI*6)*1.3,th=x/100;pos.push(Math.sin(th)*r,y,Math.cos(th)*r*sz);if(i<N&&j<Q){const k=i*(Q+1)+j;idx.push(k,k+1,k+Q+1,k+1,k+Q+2,k+Q+1)}}}const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setAttribute('uv',new T.Float32BufferAttribute(pos.filter((_,i)=>i%3!==2).map(v=>v/60),2));g.setIndex(idx);g.computeVertexNormals();return mesh(g,m)};
const R=62,HZ=.95;
const headG=(()=>{const g=new T.SphereGeometry(R,64,48),p=g.attributes.position;for(let i=0;i<p.count;i++){let x=p.getX(i),y=p.getY(i),z=p.getZ(i);const q=y/R;x*=q<0?1-.13*q*q:1-.03*q;if(q<0&&z>0)z*=1+.03*q;const ck=Math.exp(-(((Math.abs(x)-34)/18)**2+((y+16)/16)**2));if(z>0){z+=ck*3.2}p.setXYZ(i,x,y*1.04,z*HZ)}g.computeVertexNormals();return g})();
const stub=(()=>{const g=headG.clone(),p=g.attributes.position,c=[];for(let i=0;i<p.count;i++){const y=p.getY(i);if(y<0)p.setXYZ(i,p.getX(i)*(1+.10*Math.min(1,-y/34)),y*1.05,p.getZ(i))}g.computeVertexNormals();for(let i=0;i<p.count;i++){const x=p.getX(i),y=p.getY(i),z=p.getZ(i);const k=cl((-8-y)/14)*cl((z+22)/26)*(1-.65*Math.exp(-((x/17)**2+((y+31)/6)**2)));c.push(1-.24*k,1-.20*k,1-.13*k)}g.setAttribute('color',new T.Float32BufferAttribute(c,3));return g})();
const surf=(x,y)=>Math.sqrt(Math.max(0,1-(x/R/.97)**2-(y/R/1.04)**2))*R*HZ;
const FEM=['w1','w2','maa','bua','neha'];
function hand(m){const g=new T.Group();g.add(sp(m,[0,0,0],[15,17,11]));for(let i=0;i<4;i++)g.add(cap(m,4.6,9,[-9.5+i*6.3,-17+Math.abs(i-1.5)*1.6,2],[.25,0,(i-1.5)*.09]));g.add(cap(m,5,9,[15,-3,5],[0,0,.75]));return g}
function build(who,p){who=p.like||who;const G=new T.Group(),fem=FEM.includes(who),sk=skin(p.skin),top=cloth(p.top),leg=cloth(p.leg),A={who,fem,p,G};
 A.body=new T.Group();G.add(A.body);A.legs=[];
 if(!fem)for(const q of[0,1]){const sh=new T.Group(),m=mat(p.shoe,.45,{clearcoat:.3});sh.add(sp(m,[0,3,10],[17,13,31]),sp(m,[0,8,-8],[15,15,16]),mesh(new RoundedBoxGeometry(35,7,62,4,3),mat('#e9e4da',.7),[0,-6,9]));G.add(sh);A.legs.push(sh)}
 if(fem){const rad=y=>y<150?58+22*((150-y)/150)**1.3:y<215?58-8*Math.sin((y-150)/65*Math.PI):58-(y-215)*.12;A.body.add(lathe([[0,4],[78,5],[81,14],[72,70],[60,140],[51,185],[57,235],[52,272],[34,293],[17,303],[0,305]],top));
  const gold=mat('#e9b23c',.35,{metalness:.65});A.body.add(mesh(new T.TorusGeometry(80,4,10,60),gold,[0,17,0],[1,.74,1],[Math.PI/2,0,0]));
  const pal=cloth(who==='w1'?'#f3dfa8':'#d9483b');A.body.add(wrap(rad,[[1.7,95],[1.1,150],[.35,205],[-.35,255],[-.72,284]],25,pal));for(const e of[-1,1])A.body.add(wrap(rad,[[1.7,95+e*24],[1.1,150+e*22],[.35,205+e*23],[-.35,255+e*22],[-.72,284+e*14]],2.4,gold,.74,5));
  for(const q of[-22,22])A.body.add(sp(mat(p.shoe,.5),[q,5,46],[15,8,20]))}
 else if(who==='kaka'){const rad=y=>y<150?70-(y-60)*.02:y<230?66:62;A.body.add(lathe([[0,72],[66,72],[72,78],[68,130],[63,180],[65,232],[57,272],[36,293],[17,303],[0,305]],top));
  const g=cloth('#cf3d30');A.body.add(tube([V3(-42,280,22),V3(-46,300,-12),V3(-16,304,-32),V3(16,304,-32),V3(46,300,-12),V3(42,280,22)],10,g));A.body.add(wrap(rad,[[-.62,284],[-.5,245],[-.44,190]],13,g));A.body.add(wrap(rad,[[.62,284],[.5,240],[.44,168]],13,g));for(const[a,y]of[[-.44,199],[.44,177],[.44,188]])A.body.add(wrap(rad,[[a-.19,y],[a+.19,y]],1.8,mat('#f7e3cf',.8),.74,5.5));
  for(let i=0;i<3;i++)A.body.add(sp(mat('#b98a3a',.4),[0,262-i*24,48.5],3.2))}
 else if(who==='ravi'){const tee=cloth('#a86a9a'),jk=jacketM(),J=[[69,112],[71,120],[69,165],[70,212],[68,246],[60,276],[40,295]];
  A.body.add(lathe([[0,120],[56,120],[63,127],[62,165],[63,210],[61,245],[53,275],[33,293],[18,302],[0,304]],tee,.78));A.body.add(sp(leg,[0,126,0],[57,30,43]));A.body.add(mesh(new T.TorusGeometry(20,4.4,12,40),tee,[0,300,1],[1,.95,1],[Math.PI/2+.12,0,0]));
  const pts=new T.CatmullRomCurve3(J.map(q=>V3(q[0],q[1]))).getPoints(36),g=new T.LatheGeometry(pts.map(q=>new T.Vector2(q.x,q.y)),60,.52,Math.PI*2-1.04);g.scale(1,1,.8);g.computeVertexNormals();A.body.add(mesh(g,jk));
  for(const e of[-1,1]){A.body.add(tube(pts.filter((_,i)=>i%3===0).map(q=>V3(Math.sin(.52)*q.x*e,q.y,Math.cos(.52)*q.x*.8)),3.2,jk,40));A.body.add(tube(pts.filter((_,i)=>i%3===0).map(q=>V3(Math.sin(.47)*q.x*e,q.y,Math.cos(.47)*q.x*.8+.5)),1.5,mat('#8d8a86',.3,{metalness:.8}),40));
   const w=wrap(y=>70,[[e*.62,128],[e*.98,150]],2.4,jk,.8,2);A.body.add(w);
   const sh=new T.Shape();sh.moveTo(0,0);sh.lineTo(40,4);sh.quadraticCurveTo(50,-22,40,-40);sh.quadraticCurveTo(18,-30,0,-6);const f=mesh(new T.ExtrudeGeometry(sh,{depth:3,bevelEnabled:true,bevelSize:2.5,bevelThickness:2,bevelSegments:4}),jk,[e*17,303,28],[e,1,1],[-.62,e*.42,e*-.30]);A.body.add(f)}
  A.body.add(tube([V3(-27,298,20),V3(-31,306,-8),V3(0,311,-29),V3(31,306,-8),V3(27,298,20)],9,jk));A.body.add(tube(Array.from({length:25},(_,i)=>{const a=.52+i/24*(Math.PI*2-1.04);return V3(Math.sin(a)*70,114,Math.cos(a)*56)}),5,jk,60))}
 else{A.body.add(lathe([[0,118],[54,118],[61,124],[60,160],[62,210],[62,245],[54,275],[34,293],[17,303],[0,305]],top));
  A.body.add(sp(leg,[0,126,0],[54,30,40]));const pl=mesh(new RoundedBoxGeometry(11,150,4,3,2),top,[0,196,47.5],null,[-.02,0,0]);A.body.add(pl);for(let i=0;i<5;i++)A.body.add(sp(mat('#f4efe4',.35),[0,258-i*30,50],[2.8,2.8,1.8]));
  const co=cloth(who==='ravi'?'#ffffff':p.top);for(const e of[-1,1])A.body.add(mesh(new RoundedBoxGeometry(31,13,6,3,3),co,[e*15,288,31],null,[-.75,e*.35,e*-.62]));A.body.add(tube([V3(-22,292,16),V3(-25,300,-8),V3(0,304,-24),V3(25,300,-8),V3(22,292,16)],6,co));
  A.body.add(mesh(new RoundedBoxGeometry(24,25,4,3,2),top,[30,240,43.5],null,[0,.42,0]))}
 A.body.add(cap(sk,16.5,22,[0,306,0]));
 // sir
 const H=A.head=new T.Group();A.body.add(H);H.position.y=374;if(who==='ravi')H.add(mesh(stub,mat(p.skin,.5,{vertexColors:true,sheen:.5,sheenColor:'#ff9a70',sheenRoughness:.5,clearcoat:.1,clearcoatRoughness:.5}),null,[1.02,1.03,1]));else H.add(mesh(headG,sk));for(const e of[-1,1]){H.add(sp(sk,[e*61,-3,-3],[9,15,11],[0,0,e*-.15]));H.add(sp(mat('#9c5a3c',.7),[e*66,-3,1],[4,8,6]))}
 H.add(sp(sk,[0,-9,61],[9.5,9,9.5]),sp(sk,[-7,-13,57],[5.5,5,6]),sp(sk,[7,-13,57],[5.5,5,6]));
 A.eyes=[];for(const e of[-1,1]){const E=new T.Group();E.position.set(e*22,9,surf(22,9)-8);E.rotation.y=e*.2;const w=sp(mat('#fbfaf6',.16,{clearcoat:1,clearcoatRoughness:.05}),[0,0,0],[15.5,17.5,12]);const I=new T.Group();I.add(sp(mat('#5a3018',.2),[0,0,0],[8.6,8.6,3.2]),sp(mat('#120a08',.12,{clearcoat:1}),[0,0,1.4],[5,5,2.6]),sp(new T.MeshBasicMaterial({color:'#fff'}),[-2.8,3.4,3.4],[2,2,1]));E.add(w,I);
  const lidG=new T.SphereGeometry(1,32,16,0,Math.PI*2,0,Math.PI/2);const L=mesh(lidG,sk,null,[17.2,19.2,13.6]),B=mesh(lidG,sk,null,[17,19,13.4]);E.add(L,B);H.add(E);
  const br=tube([V3(-15,-2,-2),V3(-5,3,2),V3(6,3.4,2),V3(15,-1,-2)],who==='kaka'?5.6:fem?2.4:3.8,hairM(p.hair),14);br.scale.z=.7;const bg=new T.Group();bg.add(br);H.add(bg);A.eyes.push({e,E,w,I,L,B,bg})}
 // muh
 A.mouth=new T.Group();H.add(A.mouth);A.open=new T.Group();A.open.add(sp(mat('#4c0f14',.6),[0,0,0],[1,1,.34]));A.teeth=mesh(new RoundedBoxGeometry(1.2,.36,.3,3,.12),mat('#fffdf6',.3),[0,.62,.26]);A.tong=sp(mat('#e2656b',.45),[0,-.55,.16],[.62,.36,.26]);A.open.add(A.teeth,A.tong);A.mouth.add(A.open);
 const lipM=mat(who==='ravi'?'#8c4a42':'#7d2f2a',.6);A.lines={};for(const[k,c,w]of[['happy',10,21],['ok',3,14],['sad',-7,13],['mad',-4,14]]){const P=[];for(let i=0;i<=8;i++){const u=i/4-1,x=u*w,y=-30+c*(u*u-.5);P.push(V3(x,y,surf(x,y)+.6))}const l=tube(P,who==='ravi'?2.9:2.1,lipM,20);l.castShadow=false;A.lines[k]=l;A.mouth.add(l)}
 // baal
 const hm=hairM(p.hair);const hcap=(th,rx,s=1.06)=>{const g=new T.SphereGeometry(R*s,56,30,0,Math.PI*2,0,th);return mesh(g,hm,[0,2,-2],[1,1.05,.99],[rx,0,0])};
 if(who==='kaka'){const a=cloth('#ec8a2b'),b=cloth('#c96a1c');for(let i=0;i<5;i++){const r=[60,58,50,38,22][i];H.add(mesh(new T.TorusGeometry(r-6,14.5-i*.6,18,56),i%2?b:a,[0,30+i*11.5,-4],[1,.97,1],[Math.PI/2+(i%2?.13:-.11),(i%2?.1:-.1),0]))}H.add(sp(a,[0,62,-4],[44,26,43]));H.add(sp(b,[4,40,50],[15,11,9]));const tl=tube([V3(-40,24,-38),V3(-64,4,-44),V3(-70,-34,-34),V3(-66,-62,-22)],10,a);tl.scale.set(1,1,1);H.add(tl);H.add(hcap(1.75,-1.0,1.01));
  for(const e of[-1,1]){H.add(tube([V3(0,-19,63),V3(e*13,-20,62),V3(e*27,-25,54),V3(e*40,-20,45)],6.2,hm,24));H.add(sp(hm,[e*10,-20,60],[12,7.5,7]),sp(hm,[e*24,-24,54],[10,7,7]),sp(hm,[e*42,-17,43],[5,5,5]))}}
 else if(fem){H.add(hcap(1.62,-.62,1.07));for(const e of[-1,1]){H.add(tube([V3(0,58,28),V3(e*28,46,38),V3(e*50,22,30),V3(e*59,-6,8)],11,hm));H.add(sp(mat('#eab43d',.25,{metalness:.8}),[e*64,-22,3],[4.5,6,4.5]))}if(who==='w1'){H.add(tube([V3(0,10,-56),V3(-30,-20,-56),V3(-46,-60,-34),V3(-44,-104,-8)],19,hm));H.add(sp(hm,[-44,-112,-6],[14,18,14]));for(let i=0;i<6;i++){const a=i/6*6.28;H.add(sp(mat('#fff8ea',.7),[-38+Math.cos(a)*17,-46+Math.sin(a)*8,-36+Math.sin(a)*15],5))}}else H.add(sp(hm,[0,-8,-66],[34,32,26]));H.add(sp(mat('#c5162b',.4),[0,30,surf(0,30)+.6],[4.4,4.4,1.6]))}
 else if(who==='ravi'){H.add(hcap(1.5,-.98,1.09));for(const e of[-1,1]){H.add(sp(hm,[e*59,20,-8],[11,27,25]),sp(hm,[e*61,-2,2],[5,17,8]),sp(hm,[e*54,42,2],[15,17,26]))}
  for(let i=0;i<13;i++){const u=i/6-1,x=u*50,dz=1-u*u;H.add(tube([V3(x*.98,38+dz*13,19+dz*26),V3(x*1.02-5,54+dz*17+(i%2)*4,16+dz*22),V3(x*1.04-9,57+dz*24+(i%3)*3,-6+dz*8),V3(x*1.05-6,50+dz*22+(i%2)*3,-26),V3(x*1.0-2,30+dz*16,-50)],10.6+(i%3)*1.6,hm,30))}
  for(const[a,b,k,l]of[[-30,62,44,.5],[-8,70,46,.2],[16,68,45,-.2]])H.add(tube([V3(a,b-15,k+2),V3(a-7,b-3,k+4),V3(a-3,b+8,k-6),V3(a+9,b+11,k-20)],5,hm,20));
  const G=A.glass=new T.Group(),fr=mat('#516a78',.22,{clearcoat:1,clearcoatRoughness:.08}),ln=new T.MeshPhysicalMaterial({color:'#0b1412',roughness:.06,clearcoat:1,clearcoatRoughness:.03,transparent:true,opacity:.86,envMapIntensity:1.6}),sv=mat('#e8edf0',.15,{metalness:1});
  const box=(s,w,h,rd,top)=>{s.moveTo(-w+rd,h);s.lineTo(w-rd,h);s.quadraticCurveTo(w,h,w-.5,h-rd);s.lineTo(w-3.5,-h+rd*1.2);s.quadraticCurveTo(w-5,-h,w-5-rd*1.2,-h);s.lineTo(-w+5+rd*1.2,-h);s.quadraticCurveTo(-w+5,-h,-w+3.5,-h+rd*1.2);s.lineTo(-w+.5,h-rd);s.quadraticCurveTo(-w,h,-w+rd,h);return s};
  for(const e of[-1,1]){const g=new T.Group();g.position.set(e*26,8,58);g.rotation.y=e*.2;const s=box(new T.Shape(),25,17.5,6);s.holes.push(box(new T.Path(),20.8,13.6,5));g.add(mesh(new T.ExtrudeGeometry(s,{depth:4,bevelEnabled:true,bevelSize:1.3,bevelThickness:1.4,bevelSegments:4,curveSegments:14}),fr));const l=mesh(new T.ExtrudeGeometry(box(new T.Shape(),21.5,14.4,5),{depth:1,bevelEnabled:false,curveSegments:12}),ln,[0,0,2]);l.castShadow=false;g.add(l);for(const[a,b]of[[0,0],[3.4,1.8],[3.4,-1.8]])g.add(sp(sv,[e*(20.5+a*.8),14.4+b,5.6],[1.1,1.1,.7]));G.add(g);G.add(tube([V3(e*49,18,52),V3(e*60,17,34),V3(e*66,13,4),V3(e*65,4,-8)],3,fr,24))}
  G.add(tube([V3(-8,15,64),V3(0,17,66),V3(8,15,64)],3.6,fr,12));H.add(G)}
 else{H.add(hcap(1.55,-.66,1.08));const T_=who==='b'?[[-36,44,34,20],[-14,52,42,21],[10,54,43,21],[33,45,35,19]]:[[-40,38,32,18],[-22,48,40,20],[0,54,43,22],[22,52,39,21],[40,40,30,17],[12,66,22,22],[-14,66,20,21]];for(const[x,y,z,r]of T_)H.add(sp(hm,[x,y,z],[r,r*.62,r*.8],[-.5,0,-x*.012]));for(const e of[-1,1])H.add(sp(hm,[e*58,8,6],[5,16,9]));
  if(who==='a')for(const e of[-1,1])H.add(tube([V3(0,-20,surf(0,-20)+2),V3(e*10,-20.5,surf(10,-20)+2),V3(e*21,-25,surf(21,-25)+1.5)],3.4,hm,12))}
 A.sweat=sp(mat('#9ed8ff',.05,{transmission:0,clearcoat:1}),[0,0,0],[4,6,3.4]);H.add(A.sweat);
 A.hL=hand(sk);A.hR=hand(sk);G.add(A.hL,A.hR);A.dyn=new T.Group();G.add(A.dyn);A.top=who==='ravi'?jacketM():top;A.leg=leg;A.sk=sk;
 if(fem){const ban=mat('#e0424f',.25,{metalness:.3}),gd=mat('#eab43d',.25,{metalness:.8});A.ban=[ban,gd]}
 A.scene=mkScene();A.scene.add(G);return A}
let JM;function jacketM(){if(JM)return JM;const c=document.createElement('canvas');c.width=c.height=256;const x=c.getContext('2d');x.fillStyle='#808080';x.fillRect(0,0,256,256);x.lineWidth=9;x.lineCap='round';for(let i=0;i<4;i++)for(let j=0;j<4;j++){x.strokeStyle=(i+j)%2?'#a4a4a4':'#626262';x.beginPath();x.arc(32+i*64,32+j*64,18,(i*2+j)*1.1,(i*2+j)*1.1+3.6);x.stroke()}const t=new T.CanvasTexture(c);t.wrapS=t.wrapT=T.RepeatWrapping;t.repeat.set(5,3);return JM=new T.MeshPhysicalMaterial({color:'#d9c6ad',roughness:.88,bumpMap:t,bumpScale:1.6,sheen:.15,side:T.DoubleSide})}
const CH={};
function ik(a,b,l,pole){const d=b.clone().sub(a);let L=d.length();const m=l*1.99;if(L>m){d.multiplyScalar(m/L);L=m;b=a.clone().add(d)}const h=Math.sqrt(Math.max(0,l*l-L*L/4)),u=d.clone().normalize(),pv=pole.clone().sub(u.clone().multiplyScalar(pole.dot(u))).normalize();return[a.clone().add(d.multiplyScalar(.5)).add(pv.multiplyScalar(h)),b]}
const cam=new T.PerspectiveCamera(13,1,100,9000);
const clearDyn=g=>{for(const o of[...g.children]){o.geometry.dispose();g.remove(o)}};
const X0=-235,Y0=-520,SW=470,SH=570; // sprite ka dabba (2D coords)
export function ch3(c,o,WHO){const p=WHO[o.who],t=o.t||0,s=o.s||1,f=o.f||1,seed=o.who.charCodeAt(0),br=Math.sin(t*2.3+seed)*2.2;const A=CH[o.who]||(CH[o.who]=build(o.who,p));
 const wk=o.walk?t*8:0,hop=o.walk?Math.abs(Math.sin(wk))*8:0;A.body.rotation.y=o.turn==null?.30:o.turn;A.body.position.y=hop+br*.5;A.body.rotation.z=(o.walk?Math.sin(wk)*.025:Math.sin(t*1.1+seed)*.008)+(o.lean||0);
 clearDyn(A.dyn);
 if(!A.fem)for(const q of[0,1]){const ph=wk+q*Math.PI,sx=q?25:-25,fx=sx+(o.walk?Math.sin(ph)*58:0),fy=14+(o.walk?Math.max(0,Math.cos(ph))*30:0),fz=q?-8:12;const h=V3(q?21:-21,150+hop,0),a=V3(fx,fy+14,fz),[k,e]=ik(h,a,64,V3(.5,0,1));A.dyn.add(tube([h,k,e],A.who==='kaka'?22:20.5,A.leg,20));const S=A.legs[q];S.position.set(fx,fy,fz);S.rotation.set(o.walk?Math.max(0,Math.cos(ph))*.3:0,.55+(q?.15:-.25),0)}
 const armz=(sd,tg)=>{const sh=V3(sd*48,264+hop+br*.5,sd>0?-14:14),raise=cl((-tg[1]-140)/120);const b=V3(tg[0],-tg[1]+hop,sd>0?30+raise*34:34+raise*20);const[k,e]=ik(sh,b,73,V3(sd*.75,-.8,-.35));const w=e.clone().sub(k).normalize(),wr=e.clone().sub(w.clone().multiplyScalar(13));A.dyn.add(sp(A.top,sh.toArray(),[17,17,17]));const ar=tube([sh,sh.clone().lerp(k,.55),k,k.clone().lerp(wr,.5),wr],15.5,A.top,28);A.dyn.add(ar);const cu=new T.Mesh(new T.TorusGeometry(14,4.2,10,26),A.fem?A.ban[0]:A.top);cu.castShadow=true;cu.position.copy(wr);cu.quaternion.setFromUnitVectors(V3(0,0,1),w);A.dyn.add(cu);
  const H=sd>0?A.hR:A.hL;H.position.copy(e);H.quaternion.setFromUnitVectors(V3(0,-1,0),w);H.scale.set(sd>0?-1:1,1,1)};
 armz(-1,o.la||[-66,-128+(o.walk?Math.sin(wk)*14:0)]);armz(1,o.ra||[70,-128-(o.walk?Math.sin(wk)*14:0)]);
 const m=o.mood||'ok',H=A.head,lk=o.look==null?6:o.look,ly=o.lookY||0;H.rotation.set((m==='sad'?.12:m==='happy'?-.05:0)-(o.talk||0)*.05+(o.hp||0),(o.hy==null?.2:o.hy)+Math.sin(t*.9+seed)*.05,-(o.tilt||0)-Math.sin(t*1.3+seed)*.02);H.position.y=374+(o.talk||0)*2;
 const bl=((t+seed*.37)%3.4),sh=m==='shut'?1:bl<.15?1-Math.abs(bl/.075-1):0;
 for(const y of A.eyes){const wow=m==='wow'&&!A.glass;y.w.scale.set(wow?17:15.5,wow?20.5:17.5,12);y.I.position.set(lk*.62,-ly*.9,11.2);y.I.scale.setScalar(wow?.82:1);const base=m==='sus'?.3:m==='mad'?.28:m==='sad'?.2:wow?0:.05,q=Math.max(base,sh);y.L.rotation.set(-.55+q*1.55,0,m==='sad'?y.e*-.22:(m==='mad'||m==='sus')?y.e*.2:0);y.B.rotation.set(Math.PI-(-.62+(m==='happy'?.34:.08)+sh*.35),0,0);y.L.scale.set(17.2,wow?21.5:19.2,13.6);
  y.bg.position.set(y.e*(A.glass?27:23),(A.glass?36:33)+(wow?9:m==='mad'||m==='sus'?-4:0),surf(23,A.glass?37:33)+(A.glass?4:1.5));y.bg.rotation.set(-.35,y.e*.38,m==='sad'?y.e*-.34:(m==='mad'||m==='sus')?y.e*.34:y.e*-.04)}
 const mo=cl(o.talk||0),op=mo>.12||m==='wow';for(const k in A.lines)A.lines[k].visible=!op&&(k===(m==='wow'?'ok':m==='sus'||m==='mad'?'mad':m==='shut'?'happy':m));A.open.visible=op;if(op){const hgt=m==='wow'&&mo<.12?10:5+mo*13,w=m==='happy'||m==='shut'?19+mo*3:m==='wow'?10+mo*5:14+mo*3,y=-31-hgt*.25;const vz=o.vis||0;A.open.position.set(0,y,surf(0,y)-1.5+vz*2);A.open.rotation.x=.32;A.open.scale.set(w*(1-.42*vz),hgt*(1+.12*vz),14+vz*3);A.teeth.visible=hgt>8}
 if(A.glass){A.glass.position.y=m==='wow'?-6:m==='sad'?-3:0;A.glass.rotation.x=m==='wow'?.05:0}A.sweat.visible=!!o.sweat;if(o.sweat){const q=(t*.8)%1,y=34-q*34;A.sweat.position.set(-34,y,surf(-34,y)+1)}
 lights(A.scene,f);
 const tr=c.getTransform(),px=Math.min(3.55,Math.hypot(tr.a,tr.b)*s),w=Math.ceil(SW*px),h=Math.ceil(SH*px),d=SH/2/Math.tan(6.5*Math.PI/180);cam.aspect=SW/SH;cam.fov=13;cam.updateProjectionMatrix();cam.position.set(X0+SW/2,-(Y0+SH/2),d);cam.rotation.set(0,0,0);
 gl.setViewport(0,0,w,h);gl.setScissor(0,0,w,h);gl.render(A.scene,cam);
 c.save();c.translate(o.x,o.y);c.scale(s*f,s);if(!o.nosh){const g=c.createRadialGradient(0,0,4,0,0,115);g.addColorStop(0,'rgba(20,8,10,.5)');g.addColorStop(1,'rgba(20,8,10,0)');c.save();c.scale(1,.17);c.fillStyle=g;c.fillRect(-130,-130,260,260);c.restore()}
 c.drawImage(gl.domElement,2,BH-h+2,w-4,h-4,X0+2/px,Y0+2/px,SW-4/px,SH-4/px);if(o.hold){const ra=o.ra||[70,-128];c.save();c.translate(ra[0]+0,ra[1]-hop);o.hold(c);c.restore();
  /* anguthe upar */}
 c.restore()}
// ek baar bana kar rakhe gaye 3D sprite
const SPR={};export function sprite(key,w,h,px,make){if(!SPR[key]){const s=mkScene(Math.max(w,h),0);const g=make({T,mesh,sp,cap,tube,cloth,mat,V3,RB:RoundedBoxGeometry,skin});s.add(g);lights(s,1);const W=Math.ceil(w*px),H=Math.ceil(h*px),d=h/2/Math.tan(6.5*Math.PI/180);cam.aspect=w/h;cam.fov=13;cam.updateProjectionMatrix();cam.position.set(0,0,d);cam.rotation.set(0,0,0);gl.setViewport(0,0,W,H);gl.setScissor(0,0,W,H);gl.render(s,cam);const v=document.createElement('canvas');v.width=W;v.height=H;v.getContext('2d').drawImage(gl.domElement,0,BH-H,W,H,0,0,W,H);SPR[key]={v,w,h}}return SPR[key]}
export const put=(c,q)=>c.drawImage(q.v,-q.w/2,-q.h/2,q.w,q.h);
// poora 3D set (1920x1080 par z=0 bilkul pixel ke barabar)
export function set3(w,h,col,make,blur=0,env=.55){const s=new T.Scene();s.background=col?new T.Color(col):null;s.environment=ENV;s.environmentIntensity=env;make(s,{T,mesh,sp,cap,tube,cloth,mat,V3,RB:RoundedBoxGeometry});const cm=new T.PerspectiveCamera(30,w/h,50,12000);cm.position.set(0,0,540/Math.tan(15*Math.PI/180));const k=2048/w;const W=2048,H=Math.round(h*k);gl.setViewport(0,0,W,H);gl.setScissor(0,0,W,H);gl.render(s,cm);const v=document.createElement('canvas');v.width=w;v.height=h;const x=v.getContext('2d');if(blur)x.filter=`blur(${blur}px)`;x.drawImage(gl.domElement,0,BH-H,W,H,-blur*2,-blur*2,w+blur*4,h+blur*4);return v}
