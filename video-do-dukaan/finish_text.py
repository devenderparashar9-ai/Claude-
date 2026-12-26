"""timeline.json se chapters nikaal kar upload.txt banata hai"""
import json
L=json.load(open("timeline.json"))["lines"];ts=lambda n:"%d:%02d"%divmod(int(L[n]["cut"]),60)
C=[(0,"एक सड़क, दो भाई, दो दुकानें"),(7,"लाल डायरी"),(15,"एक बोरी पर असली कमाई"),(22,"मोहन का एक महीना"),(27,"कंपनी का छुपा इनाम"),(32,"सोहन की चाल"),(40,"1,500 बोरी किसने ख़रीदी?"),(47,"2 करोड़ की बिक्री"),(51,"पैसा कहाँ फँसा?"),(61,"बिल्डर का ख़ाली दफ़्तर"),(68,"लाल डायरी के नियम"),(74,"आख़िरी पन्ना"),(83,"सोहन की चाबी"),(89,"शुरू करने से पहले सच")]
open("upload.txt","w",encoding="utf8").write("""TITLE (सबसे अच्छा)
3 गुना माल बेचा, फिर भी दुकान बंद! | सीमेंट सरिया Business का सच

दूसरे TITLE (A/B टेस्ट के लिए)
दो भाई, एक सड़क, एक जैसी दुकान... एक पर ताला क्यों? | Cement Business
सीमेंट की बोरी पर बचते हैं सिर्फ़ ₹10, फिर 3 गोदाम कैसे? | Cement Sariya Business

DESCRIPTION
एक सड़क। दो भाई। दो सीमेंट सरिया की दुकानें। जिसने तीन गुना ज़्यादा माल बेचा, ताला उसी की दुकान पर लगा। क्यों?

इस कहानी में दोनों भाइयों की बही खुलती है: एक बोरी पर कितना बचता है, कंपनी का इनाम कैसे काम करता है, उधार में पैसा कहाँ फँसता है, और वो लाल डायरी के नियम, जो दुकान बचाते हैं।

सवाल: 1,500 बोरी, 90 दिन का उधार। आप माल देते या नहीं? कमेंट में "हाँ" या "ना" लिखिए।

CHAPTERS
"""+"\n".join(f"{ts(n)} {t}" for n,t in C)+"""

ज़रूरी बात: कहानी और पात्र काल्पनिक हैं। हिसाब मोटा अंदाज़ा है; हर शहर, कंपनी और समय के रेट अलग होते हैं। ये निवेश या व्यापार की सलाह नहीं है। शुरू करने से पहले अपने शहर के दुकानदारों से मिलिए।
इस वीडियो की आवाज़ और एनिमेशन कंप्यूटर (AI) की मदद से बने हैं।

#CementBusiness #SariyaBusiness #BusinessStory #HindiBusiness #UdhaarKaSach

TAGS
cement business, cement sariya business, cement dealership business, sariya business plan, cement ki dukan, building material shop, सीमेंट का बिजनेस, सरिया का बिजनेस, cement dealer profit, business story in hindi, udhaar business, credit business mistakes, working capital hindi, business case study hindi, small business ideas hindi

PINNED COMMENT
1,500 बोरी, 90 दिन का उधार, ना काग़ज़ ना गारंटी। आप माल देते या नहीं?
"हाँ" या "ना" लिखिए। और अगर वीडियो देखकर जवाब बदला हो, तो "बदल गया" लिखिए।

UPLOAD करते समय
Altered content वाला सवाल: ये कार्टून एनिमेशन है। आवाज़ AI की है, इसलिए "Yes" चुनना सुरक्षित है।
Subtitles: subtitles.srt (भाषा: Hindi)
Thumbnail: thumbnail.jpg
""")
