#!/usr/bin/env python3
"""Kinetic-typography family reel, 1080x1920@30, 20 s.

Usage: render.py WORK OUT.mp4
WORK holds: fonts/*.ttf, audio.wav, bow.jpg friends.jpg mum.jpg melon.png,
            cam/%04d.jpg (camcorder, 30 fps), mir/%04d.jpg (mirror, 30 fps)
Optional: --still T[,T...] writes WORK/stills.jpg instead of a video.
"""
import sys, math, subprocess, os
from functools import lru_cache
from concurrent.futures import ProcessPoolExecutor
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
cv2.setNumThreads(1)
W, H, FPS, DUR = 1080, 1920, 30, 20.0
WORK, OUT = sys.argv[1], sys.argv[2]
F = dict(serif='Oranienbaum', ital='PlayfairDisplayitalwght1500', hand='Caveatwght600',
         bold='InterTightwght700', boldi='InterTightitalwght1800')
WHITE, VIOLET, RED = (255, 255, 255), (98, 84, 255), (255, 52, 52)

@lru_cache(None)
def img(n): return cv2.imread(f'{WORK}/{n}')
@lru_cache(8)
def frame(d, i):
    n = len(os.listdir(f'{WORK}/{d}')); return cv2.imread(f'{WORK}/{d}/{max(1, min(n, i)):04d}.jpg')
def ease(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 3

def crop(im, cx, cy, w, size=(W, H)):
    """Sub-pixel crop: w is the crop width as a fraction of the image width."""
    ih, iw = im.shape[:2]; cw = w * iw; ch = cw * size[1] / size[0]
    if ch > ih: cw *= ih / ch; ch = ih
    x = min(max(cx * iw - cw / 2, 0), iw - cw); y = min(max(cy * ih - ch / 2, 0), ih - ch)
    s = size[0] / cw
    M = np.float32([[s, 0, -x * s], [0, s, -y * s]])
    return cv2.warpAffine(im, M, size, flags=cv2.INTER_CUBIC if s > 1 else cv2.INTER_AREA,
                          borderMode=cv2.BORDER_REPLICATE)

# ---- shots: (start, end, fn(u 0..1, t since start)) ------------------------
def photo(n, cx, cy, w0, w1): return lambda u, t: crop(img(n), cx, cy, w0 + (w1 - w0) * u)
def clip(d, t0, cx, cy, w0, w1, sp=1): return lambda u, t: crop(frame(d, int((t0 + t * sp) * 30) + 1), cx, cy, w0 + (w1 - w0) * u)
def rings(u, t):
    c = Image.new('RGB', (W, H), (15, 15, 17)); d = ImageDraw.Draw(c)
    for k, (r0, v, wd) in enumerate([(250, 330, 26), (330, 560, 18), (430, 900, 34)]):
        r = int(r0 * ease(t * 5) + v * t); d.ellipse((W/2-r, H/2-r, W/2+r, H/2+r), outline=(74, 72, 76), width=wd)
    def note(x, y, s, col, double=True):
        if s <= 0: return
        d.ellipse((x-s*.62, y+s*.5, x-s*.02, y+s*.98), fill=col); d.rectangle((x-s*.14, y-s*.75, x-s*.02, y+s*.74), fill=col)
        if double:
            d.ellipse((x+s*.28, y+s*.33, x+s*.88, y+s*.81), fill=col); d.rectangle((x+s*.76, y-s*.92, x+s*.88, y+s*.57), fill=col)
            d.polygon([(x-s*.14, y-s*.75), (x+s*.88, y-s*.95), (x+s*.88, y-s*.65), (x-s*.14, y-s*.45)], fill=col)
    b = 1 + .08 * math.sin(t * 14)
    note(520, 1120, 74*ease(t*6)*b, (214, 60, 255)); note(380, 1180, 34*ease((t-.15)*6), (60, 240, 90), False)
    note(690, 1060, 36*ease((t-.28)*6), (255, 214, 64))
    return cv2.cvtColor(np.array(c), cv2.COLOR_RGB2BGR)
def board(u, t):
    c = Image.new('RGB', (W, H), (14, 14, 17)); d = ImageDraw.Draw(c)
    k = min(3, int(t / .2175)); w = math.sin(k * 2.1) * 8
    pic = [lambda: crop(img('bow.jpg'), .5, .5, 1, (620, 620)), lambda: crop(frame('cam', 490), .48, .49, .62, (620, 620)),
           lambda: crop(img('melon.png'), .66, .46, .52, (620, 620)), lambda: crop(frame('mir', 175), .42, .33, .8, (620, 620))][k]()
    c.paste(Image.fromarray(cv2.cvtColor(pic, cv2.COLOR_BGR2RGB)), (230, 700))
    def line(p, col, wd=11): d.line([(x+w, y-w) for x, y in p], fill=col, width=wd, joint='curve')
    star = [(150+70*(1 if i % 2 == 0 else .42)*math.sin(i*math.pi/5), 455-70*(1 if i % 2 == 0 else .42)*math.cos(i*math.pi/5)) for i in range(11)]
    line(star, (104, 92, 255)); line([(900, 1420), (960, 1350), (950, 1440), (1010, 1370)], (64, 245, 96))
    hx = [(930+4.2*16*math.sin(a)**3, 450-4.2*(13*math.cos(a)-5*math.cos(2*a)-2*math.cos(3*a)-math.cos(4*a))) for a in np.linspace(0, 2*math.pi, 50)]
    line(hx, (255, 52, 160)); line([(100, 1450), (150, 1400), (200, 1450), (250, 1400)], (255, 205, 60))
    return cv2.cvtColor(np.array(c), cv2.COLOR_RGB2BGR)
def end(u, t):
    c = np.zeros((H, W, 3), np.uint8); a = ease(t*3) * (1 - ease((t-.95)*3)); col = (int(215*a),)*3
    for p in ([(490, 965), (540, 915), (590, 965)], [(503, 955), (503, 1015), (577, 1015), (577, 955)]):
        cv2.polylines(c, [np.int32(p)], False, col, 3, cv2.LINE_AA)
    hx = np.int32([(540+1.05*16*math.sin(x)**3, 980-1.05*(13*math.cos(x)-5*math.cos(2*x)-2*math.cos(3*x)-math.cos(4*x))) for x in np.linspace(0, 6.283, 40)])
    cv2.polylines(c, [hx], True, col, 2, cv2.LINE_AA); return c

SHOTS = [
 (0.00, 1.77, clip('mir', 1.2, .5, .5, 1, .9)),
 (1.77, 2.70, rings),
 (2.70, 3.30, photo('friends.jpg', .56, .72, .72, .66)),
 (3.30, 4.57, photo('mum.jpg', .48, .5, .75, .68)),
 (4.57, 5.70, clip('cam', 13.2, .5, .5, 1, .94)),
 (5.70, 6.57, board),
 (6.57, 7.73, photo('melon.png', .5, .45, .75, .69)),
 (7.73, 9.17, clip('cam', 4.9, .5, .5, .96, 1)),
 (9.17, 10.27, photo('mum.jpg', .46, .46, .52, .58)),
 (10.27, 11.63, photo('friends.jpg', .53, .76, .62, .70)),
 (11.63, 14.35, clip('mir', 3.3, .5, .48, .92, .8)),
 (14.35, 15.23, photo('bow.jpg', .5, .5, .56, .53)),
 (15.23, 16.07, clip('cam', 10.5, .5, .5, .9, .86)),
 (16.07, 16.95, photo('melon.png', .52, .45, .70, .66)),
 (16.95, 17.79, photo('friends.jpg', .56, .72, .66, .70)),
 (17.79, 18.60, photo('mum.jpg', .48, .5, .70, .73)),
 (18.60, 20.0, end),
]
# ---- words: start, end, text, font, size, colour, y ------------------------
WORDS = [
 (0.09, .87, 'клянусь,', 'serif', 150, WHITE, 1180), (.87, 1.13, 'что', 'serif', 120, WHITE, 1180),
 (1.13, 1.47, 'меня', 'serif', 130, WHITE, 1180), (1.47, 1.77, 'спасла', 'ital', 170, WHITE, 1180),
 (1.77, 2.40, 'музыка,', 'bold', 150, WHITE, 900), (2.40, 2.70, 'и', 'serif', 130, WHITE, 900),
 (2.70, 3.00, 'люди,', 'bold', 180, WHITE, 1540), (3.00, 3.30, 'которые', 'serif', 140, WHITE, 1540),
 (3.30, 3.73, 'были', 'serif', 150, WHITE, 1330), (3.73, 4.57, 'рядом.', 'boldi', 200, WHITE, 1330),
 (4.57, 5.07, 'поддерживали', 'serif', 140, WHITE, 1540), (5.07, 5.40, 'все', 'serif', 140, WHITE, 1540), (5.40, 5.70, 'мои', 'serif', 140, WHITE, 1540),
 (5.70, 6.57, 'начинания', 'hand', 175, WHITE, 600),
 (6.57, 7.13, 'моя', 'serif', 150, WHITE, 1240), (7.13, 7.73, 'семья,', 'ital', 230, WHITE, 1240),
 (7.73, 8.03, 'люди,', 'bold', 150, WHITE, 1540), (8.03, 8.57, 'в которых', 'serif', 140, WHITE, 1540),
 (8.57, 8.90, 'течёт', 'ital', 170, WHITE, 1540), (8.90, 9.17, 'моя', 'serif', 140, WHITE, 1540),
 (9.17, 10.27, 'кровь.', 'bold', 250, RED, 1390),
 (10.27, 10.87, 'преданных', 'serif', 150, WHITE, 1500), (10.87, 11.27, 'фанатов,', 'boldi', 180, WHITE, 1500), (11.27, 11.63, 'кстати,', 'hand', 190, WHITE, 1500),
 (11.63, 11.90, 'я', 'serif', 150, WHITE, 1230), (11.90, 12.27, 'тоже', 'serif', 150, WHITE, 1230), (12.27, 12.63, 'считаю', 'serif', 150, WHITE, 1230),
 (12.63, 14.35, 'семьёй.', 'ital', 250, WHITE, 1230),
 (14.35, 18.60, 'Моя', 'bold', 250, VIOLET, 1400), (14.79, 18.60, 'семья', 'bold', 250, VIOLET, 1605),
]
@lru_cache(None)
def word(txt, fn, size):
    f = ImageFont.truetype(f'{WORK}/fonts/{F[fn]}.ttf', size)
    tr = -size * .035 if fn.startswith('bold') else 0            # tight grotesque, as in the reference
    wd = sum(f.getlength(c) + tr for c in txt); m = Image.new('L', (W, int(1.6 * size) + 160)); d = ImageDraw.Draw(m)
    x = (W - wd) / 2
    for c in txt: d.text((x, m.height / 2), c, font=f, fill=255, anchor='lm'); x += f.getlength(c) + tr
    sh = np.array(m.filter(ImageFilter.GaussianBlur(26)), np.float32) / 255
    return np.array(m, np.float32) / 255, np.clip(sh * 1.5, 0, 1)

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - .38 * np.clip(((xx/W-.5)**2*1.3 + (yy/H-.5)**2*1.5) * 2.2, 0, 1))[..., None]
def render(i):
    t = i / FPS + 1e-4
    a, b, fn = next(s for s in SHOTS if s[0] <= t < s[1])
    im = fn((t-a)/(b-a), t-a).astype(np.float32) / 255
    if fn not in (rings, board, end):
        im = np.clip(im, 0, 1); im = im * .93; im = im + .28 * (im*im*(3-2*im) - im)
        g = im.mean(2, keepdims=True); im = (g + (im-g) * 1.08) * VIG
    for s, e, txt, f, sz, col, y in WORDS:
        if not s <= t < e: continue
        m, sh = word(txt, f, sz); k = ease((t-s) * 7.5); z = 1.06 - .06*k + .012*(t-s)
        M = cv2.getRotationMatrix2D((W/2, m.shape[0]/2), 0, z)
        m2 = cv2.warpAffine(m, M, (W, m.shape[0])); s2 = cv2.warpAffine(sh, M, (W, m.shape[0]))
        if k < .9: m2 = cv2.GaussianBlur(m2, (0, 0), .5 + 7*(1-k))
        y0 = y - m.shape[0]//2; r = im[y0:y0+m.shape[0]]
        r *= 1 - .55 * k * s2[..., None]
        al = (m2 * (.35 + .65*k))[..., None]; r[:] = r*(1-al) + np.float32(col[::-1])/255*al
    if fn is not end: im += np.repeat(np.repeat(np.random.default_rng(i).normal(0, .016, (H//2, W//2, 1)).astype(np.float32), 2, 0), 2, 1)
    return (np.clip(im, 0, 1) * 255 + .5).astype(np.uint8)

def chunk(a):
    k, lo, hi = a; p = f'{WORK}/part{k}.mp4'
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
        '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-threads', '1', '-preset', 'fast', '-crf', '17', '-pix_fmt', 'yuv420p',
        '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', p], stdin=subprocess.PIPE)
    for i in range(lo, hi): ff.stdin.write(render(i).tobytes())
    ff.stdin.close(); assert ff.wait() == 0; return p
if __name__ == '__main__':
    if '--still' in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index('--still')+1].split(',')]
        with ProcessPoolExecutor(4) as ex: fr = [cv2.resize(f, (270, 480), interpolation=cv2.INTER_AREA) for f in ex.map(render, [round(x*FPS) for x in ts])]
        while len(fr) % 7: fr.append(fr[0]*0)
        cv2.imwrite(f'{WORK}/stills.jpg', np.vstack([np.hstack(fr[j:j+7]) for j in range(0, len(fr), 7)])); sys.exit()
    n = int(DUR*FPS); q = 12; cuts = [n*k//q for k in range(q+1)]
    with ProcessPoolExecutor(4) as ex: parts = list(ex.map(chunk, [(k, cuts[k], cuts[k+1]) for k in range(q)]))
    open(f'{WORK}/l.txt', 'w').write(''.join(f"file '{os.path.abspath(p)}'\n" for p in parts))
    subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{WORK}/l.txt', '-i', f'{WORK}/audio.wav', '-map', '0:v', '-map', '1:a',
        '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-t', str(DUR), '-movflags', '+faststart', OUT])
