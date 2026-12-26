// node render.js <startFrame> <endFrame> <out.mp4>  |  node render.js still <outdir> lines|<sec,sec,..>
const K=require('./rig'),Z=require('./scenes'),fs=require('fs'),{spawn}=require('child_process');
const TL=JSON.parse(fs.readFileSync(__dirname+'/timeline.json')),L=TL.lines,FPS=30,{W,H}=K;const cv=K.createCanvas(W,H),c=cv.getContext('2d');
const vg=K.createCanvas(W,H);{const v=vg.getContext('2d'),g=v.createRadialGradient(960,540,620,960,540,1180);g.addColorStop(0,'rgba(0,0,0,0)');g.addColorStop(1,'rgba(20,5,15,.34)');v.fillStyle=g;v.fillRect(0,0,W,H)}
const same=new Set([23,24]);// ek hi panna chalta rahe
function draw(G){let n=0;while(n+1<L.length&&G>=L[n+1].cut)n++;const l=L[n],T=G-l.cut,D=(L[n+1]?L[n+1].cut:TL.dur)-l.cut;Z.now(G);
 const S={G,T,D,n,d:l.dur+.12,u:K.cl(T/D),an:i=>G-L[i].start,dn:i=>L[i].dur,k:sp=>{const q=G-l.start;return l.sp===sp&&q>=0&&q<l.dur?l.env[Math.floor(q*30)]||0:0}};
 c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;c.fillStyle='#000';c.fillRect(0,0,W,H);c.save();Z.V[n](c,S);c.restore();c.globalAlpha=1;c.drawImage(vg,0,0);
 if(T<.12&&n&&!same.has(n)&&l.sec){c.globalAlpha=.5*(1-T/.12);c.fillStyle='#fff3d0';c.fillRect(0,0,W,H);c.globalAlpha=1}}
if(process.argv[2]==='still'){const d=process.argv[3],a=process.argv[4];fs.mkdirSync(d,{recursive:true});const Q=a==='lines'?L.map((l,i)=>['L'+l.n,(L[i+1]?L[i+1].cut:TL.dur-1)-.25]):a.split(',').map(x=>['t'+x,+x]);Q.forEach(([n,t],i)=>{try{draw(t);const m=K.createCanvas(640,360);m.getContext('2d').drawImage(cv,0,0,640,360);K.txt(m.getContext('2d'),n,60,335,34,'#0f0');fs.writeFileSync(`${d}/${String(i).padStart(3,'0')}.jpg`,m.toBuffer('image/jpeg',85))}catch(e){console.log(n,e.stack.split('\n').slice(0,3).join(' '))}})}
else{const[a,b,o]=[+process.argv[2],+process.argv[3],process.argv[4]];const ff=spawn('ffmpeg',['-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-s',`${W}x${H}`,'-r',FPS,'-i','-','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709','-threads','2',o],{stdio:['pipe','inherit','inherit']});
 (async()=>{for(let f=a;f<b;f++){draw(f/FPS);if(!ff.stdin.write(Buffer.from(cv.data())))await new Promise(r=>ff.stdin.once('drain',r))}ff.stdin.end();fs.writeFileSync(o+'.json',JSON.stringify(Z.EV))})()}
