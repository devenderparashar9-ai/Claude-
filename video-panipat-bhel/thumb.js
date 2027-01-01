// thumb.html -> thumbnail.jpg (1280x720)
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1280,height:720}});await p.goto('file://'+__dirname+'/thumb.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);await p.screenshot({path:__dirname+'/thumbnail.jpg',type:'jpeg',quality:94});await b.close()})()
