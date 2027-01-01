// renders motion-graphic shots: node gfx.js k n
const {chromium}=require('playwright'),{spawn}=require('child_process'),fs=require('fs');const [k,n]=process.argv.slice(2).map(Number);
(async()=>{const J=JSON.parse(fs.readFileSync('gfxlist.json'));const b=await chromium.launch();const g=await b.newPage({viewport:{width:1920,height:1080}});await g.goto('file://'+__dirname+'/gfx/index.html');await g.evaluate(()=>document.fonts.ready);
for(let q=0;q<J.length;q++){if(q%n!=k)continue;const s=J[q];if(fs.existsSync(s.out))continue;await g.evaluate(([a,p])=>{setup(a,p);frame(5,9)},[s.name,s.P]);await g.waitForTimeout(200);
const f=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-c:v','mjpeg','-r','25','-i','-','-vf','scale=in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p,setsar=1',...('-an -c:v libx264 -preset veryfast -crf 11 -g 50 -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv -video_track_timescale 12800 -f mp4').split(' '),s.out+'.t'],{stdio:['pipe','inherit','inherit']});
for(let i=0;i<s.N;i++){await g.evaluate(([t,d])=>frame(t,d),[i/25,s.N/25]);const x=await g.screenshot({type:'jpeg',quality:96});if(!f.stdin.write(x))await new Promise(r=>f.stdin.once('drain',r))}
f.stdin.end();await new Promise(r=>f.on('close',r));fs.renameSync(s.out+'.t',s.out);console.log(s.name,s.N)}await b.close()})()
