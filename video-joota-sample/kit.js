// jooton wali video ka saamaan (original vector art)
const K=require('./rig');const {W,H,INK,cl,ease,lerp,back,rnd,rr,el,poly,line,txt,bg,fs}=K;
const RED='#d5303a',GRN='#1f8a4c',BLU='#1f5f8b',YEL='#ffd34d';
const SKY={dawn:['#f7a76c','#fde0b0'],day:['#7ccbf0','#dff3fb'],eve:['#5b4186','#f6985f'],night:['#0f1533','#333c6d']};
function road(tm){return bg('rd'+tm,c=>{const g=c.createLinearGradient(0,0,0,760);g.addColorStop(0,SKY[tm][0]);g.addColorStop(1,SKY[tm][1]);c.fillStyle=g;c.fillRect(0,0,2600,H);if(tm==='night'){for(let i=0;i<110;i++)el(c,rnd(i)*2600,rnd(i+300)*330,2,2,'#fff',null);el(c,2150,150,54,54,'#fdf3cf',null)}else if(tm!=='day'){el(c,1300,tm==='eve'?500:430,90,90,'#fff0b8',null)}else for(let i=0;i<5;i++){for(const[a,b]of[[0,0],[60,-22],[125,4]])el(c,180+i*520+a,130+i%2*70+b,64,34,'rgba(255,255,255,.85)',null)}
 c.globalAlpha=.4;for(let i=0;i<15;i++){const h=150+rnd(i+3)*190;c.fillStyle=tm==='night'?'#0b1030':tm==='eve'?'#4b2c5c':'#7e93a3';c.fillRect(i*180-20,720-h,130+rnd(i)*40,h+60)}c.globalAlpha=1;
 for(let i=0;i<9;i++){const x=i*320+40;line(c,[[x,780],[x,640]],'#6b4429',18);for(const[a,b,r]of[[-46,600,62],[42,600,66],[0,545,74]])el(c,x+a,b,r,r*.86,tm==='night'?'#1f4a3b':'#5f9e52',INK,4)}
 c.fillStyle='#c4a883';c.fillRect(0,770,2600,90);line(c,[[0,770],[2600,770]],INK,4);c.fillStyle='#6f6a70';c.fillRect(0,860,2600,240);line(c,[[0,860],[2600,860]],INK,5);for(let i=0;i<14;i++)rr(c,i*200+20,966,110,14,3,'#f1e6c8',null);for(let i=0;i<60;i++){c.globalAlpha=.16;el(c,rnd(i+50)*2600,790+rnd(i+70)*60,24+rnd(i)*40,5,'#5a4632',null)}c.globalAlpha=1;
 const t={dawn:'rgba(255,150,70,.12)',eve:'rgba(120,50,110,.2)',night:'rgba(10,14,60,.42)'}[tm];if(t){c.fillStyle=t;c.fillRect(0,0,2600,H)}},2600)}

// joota (sneaker), pair ki taraf se: panja daayi taraf
function shoe(c,x,y,s=1,col='#d5303a',rot=0){c.save();c.translate(x,y);c.scale(s,s);c.rotate(rot);
 c.beginPath();c.moveTo(-100,-86);c.quadraticCurveTo(-70,-70,-34,-88);c.quadraticCurveTo(0,-48,46,-34);c.quadraticCurveTo(108,-24,112,14);c.lineTo(-106,14);c.quadraticCurveTo(-116,-40,-100,-86);fs(c,col,INK,6);
 c.beginPath();c.moveTo(62,-30);c.quadraticCurveTo(54,-4,64,14);c.lineTo(112,14);c.quadraticCurveTo(108,-22,62,-30);fs(c,'#fff6e6',INK,5);
 c.beginPath();c.moveTo(-74,8);c.quadraticCurveTo(-50,-36,4,-26);c.lineTo(-10,-8);c.quadraticCurveTo(-44,-14,-52,8);c.closePath();fs(c,'#fff6e6',INK,4);
 for(let i=0;i<4;i++)line(c,[[-26+i*19,-72+i*11],[-8+i*19,-84+i*13]],'#fff',7);
 c.beginPath();c.roundRect(-116,10,236,28,14);fs(c,'#fff',INK,6);line(c,[[-100,25],[104,25]],'#c9c1b5',4);c.restore()}
const BC=['#e8a04a','#6fa8c9','#d97b6c','#8bb878','#b493c9','#e3c15a'];
function box(c,x,y,s,n,col){c.save();c.translate(x,y);c.scale(s,s);rr(c,-74,-46,148,46,3,col,INK,4);rr(c,-78,-52,156,17,3,'#fff1d2',INK,4);rr(c,26,-32,40,28,3,'#fff',INK,2.5);txt(c,String(n),46,-16,26,INK,{st:null});c.restore()}
// dukaan andar se
function shop(k='d'){return bg('jshop'+k,c=>{const g=c.createLinearGradient(0,0,0,820);g.addColorStop(0,'#f4d9ab');g.addColorStop(1,'#e2b67a');c.fillStyle=g;c.fillRect(0,0,W,H);
 rr(c,40,120,1840,640,8,'#8c5a38');rr(c,58,138,1804,604,4,'#5d3a26',null);
 for(let r=0;r<4;r++){for(let i=0;i<11;i++){const n=[6,11,7,6,10,11,6,11,7,10,6][(i+r*3)%11];for(let q=0;q<2;q++)box(c,140+i*164,282+r*150-q*50,.98,n,BC[(i*2+r+q*3)%6])}rr(c,48,282+r*150,1824,16,3,'#b57a48',INK,4)}
 c.fillStyle='#b98d6a';c.fillRect(0,820,W,260);c.fillStyle='#9a6f4f';c.fillRect(0,770,W,52);line(c,[[0,822],[W,822]],INK,6);for(let i=0;i<13;i++)line(c,[[i*200-200,1080],[i*165-20,824]],'rgba(60,30,20,.25)',4);
 const h=c.createRadialGradient(960,60,20,960,120,1250);h.addColorStop(0,'rgba(255,240,180,.38)');h.addColorStop(1,'rgba(50,18,20,.40)');c.fillStyle=h;c.fillRect(0,0,W,H)})}
function counter(c,x,y,w=620){rr(c,x-w/2,y-30,w,34,8,'#f0d2a0');rr(c,x-w/2+16,y+4,w-32,300,6,'#7a4a2e');rr(c,x-w/2+44,y+40,w-88,180,8,'#a86f45',INK,4);txt(c,'बिट्टू फुटवियर',x,y+132,58,'#ffe9b8',{sw:10})}
function shopFront(c,x,y,s,o){c.save();c.translate(x,y);c.scale(s,s);rr(c,-400,-640,800,640,6,'#f0cf9c');rr(c,-420,-668,840,38,5,'#b5673d');
 rr(c,-384,-600,768,132,14,'#8e2140');txt(c,'बिट्टू फुटवियर',36,-530,92,'#ffe9a8',{st:null});shoe(c,-300,-512,.62,'#f3b62c',-.08);
 rr(c,-340,-430,680,430,4,'#33272a');c.save();c.beginPath();c.rect(-336,-426,672,424);c.clip();c.fillStyle='#6d452c';c.fillRect(-340,-430,680,430);for(let r=0;r<4;r++){for(let i=0;i<6;i++)for(let q=0;q<2;q++)box(c,-270+i*108,-330+r*100-q*34,.66,[6,8,9,7,11,10][(i+r)%6],BC[(i+r+q*2)%6]);line(c,[[-336,-328+r*100],[336,-328+r*100]],'#b57a48',9)}
 const g=c.createRadialGradient(0,-400,10,0,-380,460);g.addColorStop(0,'rgba(255,235,160,.55)');g.addColorStop(1,'rgba(255,220,130,0)');c.fillStyle=g;c.fillRect(-340,-430,680,430);
 const h=428*(1-o);if(h>3){rr(c,-336,-428,672,h,2,'#a9b4bd',INK,4);for(let i=0;i<15;i++){const yy=-428+h-i*29;if(yy>-428)line(c,[[-336,yy],[336,yy]],'#84909a',5)}}c.restore();
 for(let i=0;i<9;i++){const a=i*93-372;line(c,[[a,-640],[a+46,-606]],'#7a4a2e',3);el(c,a+46,-604,12,13,['#f3b62c','#e8662e'][i%2],INK,3)}c.restore()}
module.exports={...K,RED,GRN,BLU,YEL,BC,road,shoe,box,shop,counter,shopFront};
