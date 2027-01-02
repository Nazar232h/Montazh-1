"""Render one transparent 1440x1080 PNG per lyric line plus the overlay filter: text.py outdir [shadow]"""
import sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont
out = sys.argv[1]
W,H = 1440,1080
S = 4                         # supersampling
SIZE, TRACK = 35, -0.045      # px and em, matched to the reference caption
BASE = 553                    # baseline, same relative place as in the reference
F = ImageFont.truetype('/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf',SIZE*S)
# (fade-in start, fade-out end, text); times follow the singing in the track
LINES = [(1.35,4.95,'Желбіреген желкенім,'),
         (4.95,8.45,'Жол салады арманға.'),
         (8.45,15.95,'Тағдыр сынап тағы қарсы болсада,'),
         (15.95,19.6,'Жұлдызсыз қалған ғаламда,'),
         (19.6,24.4,'Жарығым жоғалмай,'),
         (25.3,31.9,'Келемін қалай?')]
parts=[]; prev='[bg]'
for i,(a,b,t) in enumerate(LINES):
    adv = lambda s: F.getlength(s)+TRACK*SIZE*S*len(s)
    im = Image.new('L',(W*S,80*S)); d = ImageDraw.Draw(im)
    x0 = (W*S-adv(t))/2
    for j,c in enumerate(t):
        d.text((x0+adv(t[:j]),55*S),c,font=F,fill=255,anchor='ls')
    im = im.resize((W,80),Image.LANCZOS)
    c = Image.new('RGBA',(W,80),(242,234,231,0)); c.putalpha(im)
    if len(sys.argv) > 2:     # soft shadow, for footage with bright shots
        g = im.filter(ImageFilter.GaussianBlur(6)).point(lambda v: min(190,int(v*1.5)))
        sh = Image.new('RGBA',(W,80),(0,0,0,0)); sh.putalpha(g)
        c = Image.alpha_composite(sh,c)
    c.save(f'{out}/l{i}.png')
    parts.append(f'[{i+2}:v]format=rgba,fade=in:st={a}:d=0.5:alpha=1,fade=out:st={b-.45:.2f}:d=0.45:alpha=1[t{i}]')
    parts.append(f"{prev}[t{i}]overlay=0:{BASE-55}:enable='between(t,{a},{b})'[v{i}]"); prev=f'[v{i}]'
print(';'.join(parts))
