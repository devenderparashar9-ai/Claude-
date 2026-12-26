const K=require('./rig'),fs=require('fs');const cv=K.createCanvas(1920,1080),c=cv.getContext('2d');
c.drawImage(K.street('day',1),-300,0);c.fillStyle='rgba(10,12,40,.5)';c.fillRect(0,0,1920,1080);
const g=c.createRadialGradient(1340,640,40,1340,640,760);g.addColorStop(0,'rgba(255,214,90,.85)');g.addColorStop(1,'rgba(255,214,90,0)');c.fillStyle=g;c.fillRect(0,0,1920,1080);
for(const[x,y]of[[960,1040],[1740,1040]])K.bundle(c,x,y,1.75,0);
K.bundle(c,1360,1050,3.5,1);K.txt(c,'?',1360,850,330,'#ffd34d',{sw:44});
K.ch(c,{who:'ravi',x:420,y:1420,s:3,t:1,mood:'wow',ra:[118,-250],hold:c=>K.cash(c,16,0,.55)});
c.save();c.translate(1270,150);c.rotate(-.03);K.rr(c,-600,-105,1200,210,26,'#d5303a','#fff',12);K.txt(c,'₹50,000 डूब जाते!',0,10,150,'#fff',{sw:20});c.restore();
K.txt(c,'लाल गठरी का राज़',1290,365,140,'#ffd34d',{sw:36});
const o=K.createCanvas(1280,720);o.getContext('2d').drawImage(cv,0,0,1280,720);fs.writeFileSync('out/thumbnail.jpg',o.toBuffer('image/jpeg',94));
