import sys,glob,os
from PIL import Image,ImageDraw
ids=sys.argv[2:] or sorted(os.path.basename(x)[:-4] for x in glob.glob('prev/*.jpg') if not x.startswith('prev/S'))
W=920;im=Image.new('RGB',(W*2,190*((len(ids)+1)//2)));d=ImageDraw.Draw(im)
for k,i in enumerate(ids): x,y=(k%2)*W,(k//2)*190; im.paste(Image.open(f'prev/{i}.jpg'),(x,y+20)); d.text((x+4,y+3),i,fill='yellow',font_size=16)
im.save(sys.argv[1])
