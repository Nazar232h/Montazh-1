"""Render the whole lyric as one static left-aligned block: block.py out.png [width height size step]"""
import sys
from PIL import Image, ImageDraw, ImageFont
W,H,SIZE,STEP = map(int,sys.argv[2:6]) if len(sys.argv)>2 else (1440,1080,33,39)
S = 3
LINES = ['BALNOUR - JARYQ','',
         'Желбіреген желкенім',
         'Жол салады арманға',
         'Тағдыр сынап тағы қарсы болса да',
         'Жұлдызсыз қалған ғаламда, жарығым жоғалмай',
         'Келемін қалай?']
f = ImageFont.truetype('montserrat.ttf',SIZE*S); f.set_variation_by_axes([400])
im = Image.new('L',(W*S,H*S)); d = ImageDraw.Draw(im)
x = (W*S-max(f.getlength(t) for t in LINES))/2
y = (H-STEP*(len(LINES)-1))/2 + SIZE*.35
for i,t in enumerate(LINES):
    d.text((x,(y+i*STEP)*S),t,font=f,fill=245,anchor='ls')
o = Image.new('RGBA',(W,H),(255,255,255,0)); o.putalpha(im.resize((W,H),Image.LANCZOS)); o.save(sys.argv[1])
