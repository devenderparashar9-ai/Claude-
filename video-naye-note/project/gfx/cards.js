const {chromium}=require('playwright');const path=require('path');
const L='left:90px;top:80px;',num=(n)=>`<span style="display:inline-block;background:#E8730C;color:#fff;font-weight:800;border-radius:50%;width:92px;height:92px;line-height:96px;text-align:center;font-size:62px;margin-right:26px;vertical-align:middle">${n}</span>`;
const C={
title:`<div style="position:absolute;inset:0;background:rgba(9,18,28,.62)"></div><div style="position:absolute;left:0;width:1920px;top:330px;text-align:center;color:#fff"><div style="font-weight:800;font-size:170px;line-height:1.15">नए नोट</div><div style="font-weight:800;font-size:84px;color:#FFB25C">क्या बदलेगा, क्या नहीं</div></div>`,
end:`<div style="position:absolute;inset:0;background:rgba(9,18,28,.66)"></div><div style="position:absolute;left:0;width:1920px;top:340px;text-align:center;color:#fff"><div style="font-weight:800;font-size:130px;line-height:1.2">पुराने नोट चलते रहेंगे</div><div style="font-weight:800;font-size:66px;color:#FFB25C;margin-top:14px">वीडियो शेयर करें, चैनल सब्सक्राइब करें</div></div>`,
hook1:`<div class="c" style="${L}"><div class="h" style="font-size:150px">₹10 &nbsp;₹20 &nbsp;₹100</div><div class="s" style="font-size:66px">नए नोट आने वाले हैं</div></div>`,
hook2:`<div class="c r" style="${L}"><div class="h" style="font-size:120px">पुराने नोट बेकार?</div></div>`,
hook3:`<div class="c r" style="${L}"><div class="h" style="font-size:120px">फिर बैंक की लाइन?</div></div>`,
calm:`<div class="c g" style="${L}"><div class="h">घबराइए मत</div><div class="s">पूरी बात, दो मिनट में</div></div>`,
old:`<div class="c g" style="${L}"><div class="k">सबसे ज़रूरी बात</div><div class="h" style="font-size:108px">पुराने नोट चलते रहेंगे</div></div>`,
old2:`<div class="c g" style="${L}"><div class="h" style="font-size:78px;line-height:1.4">बदलवाना ज़रूरी नहीं<br>लाइन में लगना ज़रूरी नहीं</div></div>`,
myth:`<div class="c r" style="${L}"><div class="k">ग़लतफ़हमी</div><div class="h" style="font-size:80px">“1 जनवरी से नए नोट मिलेंगे”</div></div>`,
fact:`<div class="c g" style="${L}"><div class="k">सही बात</div><div class="h" style="font-size:84px">अभी सिर्फ़ ऐलान आया है</div><div class="s">नोट मिलने की तारीख़ ख़बरों में नहीं</div></div>`,
three:`<div class="c" style="${L}"><div class="k">₹10 और ₹20 के नोट में</div><div class="h" style="font-size:112px">3 बदलाव</div></div>`,
wm:`<div class="c" style="${L}"><div class="h" style="font-size:76px">${num(1)}वॉटरमार्क</div><div class="s" style="margin-top:26px">रोशनी के सामने<br>तस्वीर ज़्यादा साफ़ दिखेगी</div></div>`,
paper:`<div class="c" style="${L}"><div class="h" style="font-size:84px">${num(3)}काग़ज़ थोड़ा मोटा</div><div class="s" style="margin-top:12px">रिपोर्ट्स के मुताबिक़</div></div>`,
hundred:`<div class="c" style="${L}"><div class="k">अब ₹100 का नोट</div><div class="h" style="font-size:96px">पारदर्शी वार्निश की परत</div></div>`,
hundred2:`<div class="c g" style="${L}"><div class="h" style="font-size:78px;line-height:1.4">धूल और नमी का असर कम<br>नोट ज़्यादा दिन चलेगा</div></div>`,
chip:`<div class="c r" style="${L}"><div class="k">अफ़वाह 1</div><div class="h" style="font-size:96px">नोट में चिप लगेगी?</div><div class="s">ऐलान में चिप की कोई बात नहीं</div></div>`,
poly:`<div class="c r" style="${L}"><div class="k">अफ़वाह 2</div><div class="h" style="font-size:96px">प्लास्टिक का नोट आ गया?</div><div class="s">पॉलीमर ट्रायल अलग योजना है, ये नोट काग़ज़ के हैं</div></div>`,
design:`<div class="c g" style="${L}"><div class="h">डिज़ाइन वही रहेगा</div><div class="s">गांधी जी की तस्वीर भी</div></div>`,
why:`<div class="c" style="${L}"><div class="k">ये बदलाव क्यों?</div><div class="h" style="font-size:78px;line-height:1.4">नक़ली नोट बनाना मुश्किल हो<br>असली नोट ज़्यादा दिन टिके</div></div>`,
scam:`<div class="c r" style="${L}"><div class="k">सावधान</div><div class="h" style="font-size:84px">नोट बदलवाने के नाम पर<br>पैसे न दें</div></div>`,
site:`<div class="c g" style="${L}"><div class="k">सही जानकारी यहाँ देखें</div><div class="h" style="font-size:104px">rbi.org.in</div></div>`,
share:`<div class="c g" style="${L}"><div class="h" style="font-size:90px">घर के बड़ों को ज़रूर भेजें</div></div>`,
ask:`<div class="c" style="${L}"><div class="k">कमेंट में बताइए</div><div class="h" style="font-size:84px">आपकी जेब का<br>सबसे फटा नोट कौन सा?</div></div>`,
};
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1920,height:1080}});
await p.goto('file://'+path.resolve('gfx/blank.html'));
for(const k in C){await p.evaluate(h=>{document.body.innerHTML=h},C[k]);await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:`gfx/c_${k}.png`,omitBackground:true})}
// UV scene, drawn as plain fibre sheets (not a banknote)
await p.goto('file://'+path.resolve('gfx/uv.html'));await p.evaluate(()=>document.fonts.ready);
const N=+process.argv[2]||330;for(let i=0;i<N;i++){await p.evaluate(t=>draw(t),i/30);await p.screenshot({path:`gfx/uv/${String(i).padStart(4,'0')}.jpg`,type:'jpeg',quality:96})}
await b.close()})();
