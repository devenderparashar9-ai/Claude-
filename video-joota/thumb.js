const K=require('./kit');const W=1920,H=1080,cv=K.createCanvas(W,H),c=cv.getContext('2d'),f=require('fs');
c.drawImage(K.dark('#a3202c','#2a0509'),0,0);c.save();c.translate(760,560);for(let i=0;i<18;i++){c.rotate(Math.PI/9);K.poly(c,[[0,0],[1700,-130],[1700,130]],'rgba(255,220,120,.10)',null)}c.restore();
for(const[x,k,n]of[[190,9,6],[1720,9,11],[1395,5,11]])for(let r=0;r<k;r++)K.box(c,x+(r%2?10:-8),1070-r*100,2.35,n,K.BC[(r*2+n)%6]);
K.ch(c,{who:'bittu',x:850,y:1640,s:3.3,t:1,mood:'wow',sweat:1,look:0,la:[-100,-262],ra:[100,-262]});
K.rr(c,40,34,900,200,28,'#fff','#2a1d1a',10);K.txt(c,'300 जोड़ी जूते',490,142,138,K.RED,{st:null});
K.rr(c,1000,34,880,200,28,K.YEL,'#2a1d1a',10);K.txt(c,'बिक्री ₹0 !',1440,142,164,'#2a1d1a',{st:null});
const o=K.createCanvas(1280,720);o.getContext('2d').drawImage(cv,0,0,1280,720);f.mkdirSync('out',{recursive:true});f.writeFileSync('out/thumbnail.jpg',o.toBuffer('image/jpeg',94));
