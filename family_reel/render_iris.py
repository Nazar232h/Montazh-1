#!/usr/bin/env python3
"""4:3 fast-cut reel: iris opening on the eye, rounded frame on black, small yellow captions.

Usage: render_iris.py WORK OUT.mp4 [--still T,T,...]
WORK as for render_43.py plus n_*.jpg (new photos) and ears/%04d.jpg (selfie clip, 30 fps).
"""
import sys, math, subprocess, os
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import numpy as np, cv2
import render_43 as b
from render_43 import W, H, FPS, WORK, OUT, crop, img, frame, ease, glyphs, glyph, put, blur, yy, xx
DUR = 20.0
def lerp(a, c, u): return a+(c-a)*u
def still(n, a, c=None, bw=False):
    """a, c = (cx, cy, width) at the start and end of the shot."""
    c = c or (a[0], a[1], a[2]*.955)
    return lambda u, t: (crop(img(n), *(lerp(p, q, u) for p, q in zip(a, c))), bw)
def clip(d, t0, a, c=None, bw=False, sp=1):
    c = c or a
    return lambda u, t: (crop(frame(d, int((t0+t*sp)*30)+1), *(lerp(p, q, u) for p, q in zip(a, c))), bw)
EYE = [(37, .361, .3865), (43, .380, .394), (49, .385, .394), (58, .311, .416), (70, .269, .427), (85, .256, .367)]
def iris(u, t):
    """Locked on the eye, then pulls back to the full frame while the circle opens."""
    i = int((1.2+t)*30)+1; fx, ex, ey = zip(*EYE); k = ease((t-.25)/1.35)**1.5; k = k*k*(3-2*k)
    w = lerp(.30, 1., k); ex, ey = np.interp(i, fx, ex), np.interp(i, fx, ey); cx = ex-(ex-.5)*k*w; cy = ey-(ey-.43)*k*w
    return crop(frame('mir', i), cx, cy, w), False
def card(d, t0):
    """Portrait clip shown whole, as a rounded card on black."""
    def f(u, t):
        w, h = 608, H; p = crop(frame(d, int((t0+t)*30)+1), .5, .5, 1-.02*u, (w, h)); c = np.zeros((H, W, 3), np.uint8)
        m = np.zeros((h, w), np.uint8); R = 56; cv2.rectangle(m, (R, 0), (w-R, h), 255, -1); cv2.rectangle(m, (0, R), (w, h-R), 255, -1)
        for q in ((R, R), (w-R-1, R), (R, h-R-1), (w-R-1, h-R-1)): cv2.circle(m, q, R, 255, -1, cv2.LINE_AA)
        x = (W-w)//2; c[:, x:x+w] = (p*(m[..., None]/255.)).astype(np.uint8); return c, False
    f.card = True; return f
def fans(u, t): return None, False

SHOTS = [
 (0.00, 1.77, iris),
 (1.77, 2.05, still('n_selfie.jpg', (.50, .74, .44))),                         # headphones
 (2.05, 2.36, still('n_studio.jpg', (.52, .46, .52), (.53, .47, .57))),
 (2.36, 2.74, still('n_duo.jpg', (.50, .555, 1), (.50, .555, .96))),
 (2.74, 3.02, still('n_selfie.jpg', (.50, .50, 1), (.50, .50, .97))),
 (3.02, 3.30, still('n_tea.jpg', (.55, .42, .74))),
 (3.30, 3.73, still('n_hug.jpg', (.54, .50, .86))),
 (3.73, 4.15, still('n_back.jpg', (.50, .47, .92))),
 (4.15, 4.57, still('n_winter.jpg', (.53, .42, .92))),
 (4.57, 5.40, still('n_suits.jpg', (.31, .48, .60), (.69, .48, .60), True)),   # pan along the group
 (5.40, 5.70, still('n_five.jpg', (.49, .50, .52))),
 (5.70, 6.12, still('n_five.jpg', (.50, .50, 1), (.50, .51, .96))),
 (6.12, 6.57, still('n_caps.jpg', (.52, .45, .90))),
 (6.57, 7.13, still('n_parents.jpg', (.48, .34, .74))),
 (7.13, 7.73, still('n_car.jpg', (.55, .56, .92), (.56, .55, .84))),
 (7.73, 8.57, clip('cam', 5.15, (.5, .452, .95))),
 (8.57, 9.17, card('ears', 0.4)),
 (9.17, 9.72, still('mum.jpg', (.42, .46, .62))),
 (9.72, 10.27, still('mum.jpg', (.50, .47, 1), (.50, .47, .93))),
 (10.27, 11.63, fans),
 (11.63, 12.63, clip('mir', 3.3, (.5, .34, .95), (.5, .33, .88))),
 (12.63, 13.44, still('n_grads.jpg', (.34, .80, .66), (.66, .80, .66))),
 (13.44, 13.91, still('bow.jpg', (.5, .42, 1), (.5, .42, .93), True)),
 (13.91, 14.35, clip('cam', 10.5, (.5, .478, .93))),
 (14.35, 14.79, still('melon.png', (.5, .42, .98))),
 (14.79, 15.23, card('ears', 2.0)),
 (15.23, 15.65, still('n_pool.jpg', (.52, .46, .66))),
 (15.65, 16.07, still('n_caps.jpg', (.70, .36, .48), None, True)),
 (16.07, 16.51, still('n_tree.jpg', (.48, .34, 1), (.48, .44, 1))),
 (16.51, 16.95, still('n_hug.jpg', (.52, .45, .56), None, True)),
 (16.95, 17.37, still('n_parents.jpg', (.5, .42, 1))),
 (17.37, 18.00, still('n_car.jpg', (.50, .50, 1), (.53, .53, .90))),
]
CAPS = [(.09, .87, 'Клянусь,'), (.87, 1.47, 'что меня'), (1.47, 1.77, 'спасла'), (1.77, 2.40, 'музыка'), (2.40, 3.0, 'и люди,'), (3.0, 3.30, 'которые'),
 (3.30, 3.73, 'были'), (3.73, 4.40, 'рядом.'), (4.57, 5.07, 'Поддерживали'), (5.07, 5.70, 'все мои'), (5.70, 6.50, 'начинания.'), (6.57, 7.13, 'Моя'), (7.13, 7.73, 'семья,'),
 (7.73, 8.03, 'люди,'), (8.03, 8.57, 'в которых'), (8.57, 9.17, 'течёт моя'), (9.17, 10.15, 'кровь.'), (10.27, 10.87, 'Преданных'), (10.87, 11.27, 'фанатов,'), (11.27, 11.63, 'кстати,'),
 (11.63, 12.27, 'я тоже'), (12.27, 12.63, 'считаю'), (12.63, 13.44, 'семьёй.')]
YELLOW = np.float32([.16, .93, .98])
def line(c, txt, size, y, col, al=1., shade=True):
    _, gl, w = glyphs(txt, 'grot', size, -.012); x0 = (W-w)/2
    if shade:                                                        # barely visible, only for bright pictures
        s = np.zeros((H//4, W//4), np.float32); cv2.rectangle(s, (int(x0/4)-2, int((y-size*.8)/4)), (int((x0+w)/4)+2, int((y+size*.15)/4)), .42, -1)
        c *= (1-cv2.resize(cv2.GaussianBlur(s, (0, 0), 6), (W, H)))[..., None]
    for ch, gx in gl: m, p = glyph(ch, 'grot', size); put(c, m, x0+gx-p, y-size*1.3, col, al)
@lru_cache(None)
def corners():
    R = 56; m = np.zeros((H*2, W*2), np.uint8); r = R*2
    cv2.rectangle(m, (r, 0), (2*W-r, 2*H), 255, -1); cv2.rectangle(m, (0, r), (2*W, 2*H-r), 255, -1)
    for p in ((r, r), (2*W-r-1, r), (r, 2*H-r-1), (2*W-r-1, 2*H-r-1)): cv2.circle(m, p, r, 255, -1)
    return cv2.resize(m, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None]/255
def grade(c, bw):
    """Print look of the reference: dense teal shadows, capped whites, crimson reds."""
    l = c@np.float32([.114, .587, .299]); l = l[..., None]
    if bw: c = np.repeat(l, 3, 2); c = c*np.float32([1.03, 1.0, .965])
    else: c = l+(c-l)*1.06
    s = c*c*(3-2*c); c = np.clip(c+.34*(s-c), 0, 1)*.92
    if not bw:
        sh = (1-np.clip(l*1.9, 0, 1))**1.5; c = c+sh*np.float32([.030, .026, -.012])
        c = c*np.float32([.985, 1.0, .955])
    hot = np.clip(c-.66, 0, 1); return c+blur(hot, 18, 8)*np.float32([.35, .42, .55])
VIG = (1-.55*np.clip((xx/W-.5)**2*1.1+(yy/H-.5)**2*1.2, 0, 1))[..., None]
def render(i):
    t = i/FPS+1e-4; r = np.random.default_rng(i); c = np.zeros((H, W, 3), np.float32)
    sh = next((s for s in SHOTS if s[0] <= t < s[1]), None)
    if sh:
        a, e, fn = sh; d = t-a; u = d/(e-a)
        if fn is fans: c = b.crowd(u, d)*(1+.45*math.exp(-d/.08)+(.5*math.exp(-(t-10.87)/.08) if t >= 10.87 else 0))
        else:
            im, bw = fn(u, d); whole = hasattr(fn, 'card'); jx, jy = 2.2*math.sin(t*5.1)+1.1*math.sin(t*11.3), 1.8*math.sin(t*4.3+1)+1.0*math.sin(t*9.7)
            z = 1.012+(.05*(1-ease(d*6)) if fn is not iris else 0)
            if whole: z, jx, jy = 1., 0., 0.
               # handheld breathing and a tiny settle after each cut
            im = cv2.warpAffine(im, np.float32([[z, 0, (1-z)*W/2+jx], [0, z, (1-z)*H/2+jy]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            c = im.astype(np.float32)/255
            if sh[0] in (7.13, 17.37): c = np.clip(c, 0, 1)**.80          # the car photo is very dark
            k = (c.max(2, keepdims=True) > .004) if whole else 1.; c = grade(c, bw)*VIG*k
        if fn is iris and t < 1.72:
            R = 6+900*ease(t/1.70*.62)**2.3/ease(.62)**2.3+34*min(1, t*5); q = np.sqrt((xx-W/2)**2+(yy-H/2)**2); c *= np.clip(R-q+.5, 0, 1)[..., None]
        g = r.normal(0, .022, (H//2, W//2, 1)).astype(np.float32); c += cv2.resize(g, (W, H))[..., None]*(c.mean(2, keepdims=True) > .004)
        c *= corners()
    for s, e, txt in CAPS:
        if s <= t < e: line(c, txt, 50, 872, YELLOW, shade=t > 1.2)
    if t >= 18.12: line(c, 'Музыка и люди рядом' if t < 18.95 else 'Моя семья', 62, H/2+20, np.float32([.97]*3), 1-ease((t-19.65)/.3), False)
    return (np.clip(c, 0, 1)*255+.5).astype(np.uint8)
def chunk(a):
    k, lo, hi = a; p = f'{WORK}/pi_{k}.mp4'
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
        '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-threads', '1', '-preset', 'veryfast', '-crf', '18', '-maxrate', '16M', '-bufsize', '20M',
        '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', p], stdin=subprocess.PIPE)
    for i in range(lo, hi): ff.stdin.write(render(i).tobytes())
    ff.stdin.close(); assert ff.wait() == 0
if __name__ == '__main__':
    with ProcessPoolExecutor(4) as ex:
        if '--still' in sys.argv:
            v = sys.argv[sys.argv.index('--still')+1]
            ts = [(s[0]+s[1])/2 for s in SHOTS] if v == 'mid' else [float(x) for x in v.split(',')]
            fr = [cv2.resize(f, (480, 360), interpolation=cv2.INTER_AREA) for f in ex.map(render, [round(x*FPS) for x in ts])]
            while len(fr) % 5: fr.append(fr[0]*0)
            cv2.imwrite(f'{WORK}/stills_iris.jpg', np.vstack([np.hstack(fr[j:j+5]) for j in range(0, len(fr), 5)])); sys.exit()
        n = int(DUR*FPS); q = 16; cuts = [n*k//q for k in range(q+1)]; only = [int(v) for v in sys.argv[sys.argv.index('--parts')+1].split(',')] if '--parts' in sys.argv else range(q)
        list(ex.map(chunk, [(k, cuts[k], cuts[k+1]) for k in only]))       # --parts 1,2,3 re-renders just those
    open(f'{WORK}/li.txt', 'w').write(''.join(f"file '{os.path.abspath(f'{WORK}/pi_{k}.mp4')}'\n" for k in range(q)))
    subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{WORK}/li.txt', '-i', f'{WORK}/audio.wav', '-map', '0:v', '-map', '1:a',
        '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-t', str(DUR), '-movflags', '+faststart', OUT])
