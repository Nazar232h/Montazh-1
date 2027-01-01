#!/usr/bin/env python3
"""4:3 family reel (1440x1080@24, 20 s): light-flash edit + red/black cut-out interstitials.

Usage: render_43.py WORK OUT.mp4 [--still T,T,...]
WORK: fonts/*.ttf audio.wav bow.jpg friends.jpg mum.jpg melon.png cam/%04d.jpg mir/%04d.jpg
      cut_{bow,mir2,mum,friends}.png  (BGRA cut-outs from a portrait matting model)
"""
import sys, math, subprocess, os
from functools import lru_cache
from concurrent.futures import ProcessPoolExecutor
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
cv2.setNumThreads(1)
W, H, FPS, DUR = 1440, 1080, 24, 20.0
WORK, OUT = sys.argv[1], sys.argv[2]
F = dict(script='MarckScript', caps='Jostwght900', grot='InterTightwght700', lob='Lobster', gar='EBGaramondwght500')
WHITE, INK, CREAM = (255, 255, 255), (12, 12, 12), (246, 240, 228)
RED = np.float32([.06, .09, .93])                                    # BGR

@lru_cache(None)
def img(n): return cv2.imread(f'{WORK}/{n}', -1 if n.startswith('cut_') else 1)
@lru_cache(8)
def frame(d, i): return cv2.imread(f'{WORK}/{d}/{max(1, min(len(os.listdir(f"{WORK}/{d}")), i)):04d}.jpg')
def ease(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 3
def blur(a, s, k=4):
    """Large gaussian via downscale: the result is smooth, so this is visually exact."""
    h, w = a.shape[:2]; b = cv2.resize(a, (w//k, h//k), interpolation=cv2.INTER_AREA)
    return cv2.resize(cv2.GaussianBlur(b, (0, 0), s/k), (w, h))
def crop(im, cx, cy, w, size=(W, H)):
    ih, iw = im.shape[:2]; cw = w*iw; ch = cw*size[1]/size[0]
    if ch > ih: cw *= ih/ch; ch = ih
    x = min(max(cx*iw-cw/2, 0), iw-cw); y = min(max(cy*ih-ch/2, 0), ih-ch); s = size[0]/cw
    return cv2.warpAffine(im, np.float32([[s, 0, -x*s], [0, s, -y*s]]), size, flags=cv2.INTER_CUBIC if s > 1 else cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)

# ---------- film shots ----------
def photo(n, cx, cy, w0, w1, bw=False, punch=None):
    def f(u, t):
        w = w0 + (w1-w0)*u
        if punch and t >= punch[0]: w *= punch[1]
        a = crop(img(n), cx, cy, w).astype(np.float32)/255
        return np.repeat(a.mean(2, keepdims=True)**1.15, 3, 2) if bw else a
    return f
def clip(d, t0, cx, cy, w0, w1):
    return lambda u, t: crop(frame(d, int((t0+t)*30)+1), cx, cy, w0+(w1-w0)*u).astype(np.float32)/255
def split(n, cx, cy, w, bg, pw=800):
    """Reference 3: the picture panel slides in and leaves a flat field for the type."""
    def f(u, t):
        c = np.full((H, W, 3), bg, np.float32); x = int(W - pw*ease(t*5+.25))
        p = crop(img(n), cx, cy, w*(1-.05*u), (pw, H)).astype(np.float32)/255; c[:, x:] = p[:, :W-x]; return c
    return f

# ---------- interstitials in the style of the supplied picture ----------
@lru_cache(None)
def smoke():
    r = np.random.default_rng(7); a = np.zeros((H+400, W+400), np.float32); amp = 1.
    for n in (3, 6, 12, 24, 48):
        a += amp*cv2.resize(r.random((n, int(n*1.33)+1)).astype(np.float32), (W+400, H+400), interpolation=cv2.INTER_CUBIC); amp *= .5
    return (a-a.min())/(a.max()-a.min())
@lru_cache(None)
def figure(n, h, cx, gam, drop=0, flip=False):
    """Place the cut-out standing on the bottom edge; returns b/w tone, matte, red rim."""
    im = img(f'cut_{n}.png'); im = im[:, ::-1].copy() if flip else im; s = h/im.shape[0]; w = im.shape[1]*s; M = np.float32([[s, 0, cx-w/2], [0, s, H-h+6+drop]])
    al = im[..., 3].copy(); k, lab, st, _ = cv2.connectedComponentsWithStats((al > 40).astype(np.uint8))
    al[lab != 1+np.argmax(st[1:, 4])] = 0
    fl = cv2.INTER_CUBIC if s > 1 else cv2.INTER_AREA
    g = cv2.warpAffine(cv2.cvtColor(im[..., :3], cv2.COLOR_BGR2GRAY), M, (W, H), flags=fl, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)/255
    a = np.clip(cv2.warpAffine(al, M, (W, H), flags=fl).astype(np.float32)/255, 0, 1)
    lo, hi = np.percentile(g[a > .9], [3, 97]); g = np.clip((g-lo)/(hi-lo), 0, 1)**gam; g = .5*g+.5*g*g*(3-2*g)
    return g*.86, a
SH = [[(0, -1), (.28, .05), (1, -.35), (.3, .75), (.12, .3)], [(-.7, .5), (-.45, -.9), (1, .55), (-.05, .05)],
      [(-1, .8), (.1, -1), (.7, .8), (.12, -.1)], [(-.8, 1), (1, -1), (.25, .35)], [(-1, -.1), (1, -.35), (-.2, .3)]]
def shards(c, t, seed, free):
    """Red splinters fly out of the figure; some stay out of focus like in the picture."""
    r = np.random.default_rng(seed); layers = [np.zeros((H//2, W//2), np.float32) for _ in range(3)]
    for i in range(13):
        a = r.uniform(-math.pi*1.08, .08*math.pi); d = (r.uniform(330, 860))*ease(t*3.2+.25) + 55*t
        x = free[0]+d*math.cos(a)*1.05; y = free[1]+d*math.sin(a)*.82; s = r.uniform(26, 78); th = r.uniform(0, 6.28)+t*r.uniform(-.9, .9)
        p = np.float32(SH[i % 5])*s; p = p@np.float32([[math.cos(th), math.sin(th)], [-math.sin(th), math.cos(th)]])+(x, y)
        cv2.fillPoly(layers[i % 3], [np.int32(p/2*16)], 1., cv2.LINE_AA, 4)
    for l, s in zip(layers, (0, 2.2, 6)):
        if s: l = cv2.GaussianBlur(l, (0, 0), s)
        l = cv2.resize(l, (W, H))[..., None]*.95; c[:] = c*(1-l)+RED*l
@lru_cache(None)
def glyphs(txt, fn, size, tr=0.):
    f = ImageFont.truetype(f'{WORK}/fonts/{F[fn]}.ttf', size); out = []; x = 0
    for ch in txt: out.append((ch, x)); x += f.getlength(ch)+tr*size
    return f, out, x
@lru_cache(None)
def glyph(ch, fn, size):
    f = ImageFont.truetype(f'{WORK}/fonts/{F[fn]}.ttf', size); p = size//2
    m = Image.new('L', (int(f.getlength(ch))+2*p, 2*size)); ImageDraw.Draw(m).text((p, size*1.3), ch, font=f, fill=255, anchor='ls')
    return np.array(m, np.float32)/255, p
def put(c, m, x, y, col, al=1.):
    x, y = int(round(x)), int(round(y)); h, w = m.shape; a, b = max(0, -y), max(0, -x); e, g = min(h, H-y), min(w, W-x)
    if e <= a or g <= b: return
    k = m[a:e, b:g, None]*al; r = c[y+a:y+e, x+b:x+g]; r[:] = r*(1-k)+np.float32(col)*k
def lobster(c, txt, x, y, size, t, spread=.055):
    """Letters arrive as blurred red ghosts and settle to white, one by one."""
    f, gl, w = glyphs(txt, 'lob', size)
    for i, (ch, gx) in enumerate(gl):
        k = ease((t-i*spread)*4.5)
        if t < i*spread: continue
        m, p = glyph(ch, 'lob', size); r = np.random.default_rng(i+len(txt)*9); d = (1-k)
        if d > .03: m = cv2.GaussianBlur(m, (0, 0), .4+13*d)
        put(c, m, x+gx-p+d*r.uniform(-150, 190), y-size*1.3+d*r.uniform(30, 210), RED*d+np.float32([.95, .95, .95])*(1-d), .45+.55*k)
def cutaway(n, h, cx, word, wx, wy, size, gam=1., seed=1, drop=0, flip=False):
    def f(u, t):
        s = smoke(); ox, oy = int(60+110*t), int(160-60*t); g, a = figure(n, h, cx, gam, drop, flip)
        z = 1+.035*u+.05*(1-ease(t*5)); M = cv2.getRotationMatrix2D((cx, H), .5*math.sin(t*1.7), z)
        g = cv2.warpAffine(g, M, (W, H), borderMode=cv2.BORDER_REPLICATE); a = cv2.warpAffine(a, M, (W, H))
        glow = np.exp(-(((xx-cx)/620)**2+((yy-(H-h*.72))/430)**2)); bg = (.05+.34*s[oy:oy+H, ox:ox+W]**1.3)*(.45+1.5*glow)
        c = np.repeat(bg[..., None], 3, 2); shards(c, t, seed, (cx, H-h*.55))
        # rim: crisp offset silhouette on the left, soft glow all round, flickering a little
        fl = .85+.15*math.sin(t*31); off = np.float32([[1, 0, -11-3*math.sin(t*9)], [0, 1, -4]])
        rim = cv2.GaussianBlur(cv2.warpAffine(a, off, (W, H)), (0, 0), 1.6); soft = np.clip(blur(a, 16)*1.25, 0, 1)*.5*fl
        for l in (soft, np.clip(rim*1.1, 0, 1)*fl): l = l[..., None]; c = c*(1-l)+RED*l
        edge = np.clip(a-cv2.GaussianBlur(a, (0, 0), 7), 0, 1)*a              # red bleeding into the hair line
        fg = np.repeat(g[..., None], 3, 2); e = np.clip(edge*1.5, 0, .75)[..., None]; fg = fg*(1-e)+RED*(.35+.65*g[..., None])*e
        c = c*(1-a[..., None])+fg*a[..., None]
        lobster(c, word, wx, wy, size, t-.02); return c
    f.cut = True; return f

# ---------- drawn concert crowd for the line about the fans ----------
def person(m, x, y, s, pose, sw, lights, hair=0):
    """One silhouette; (x, y) is the chin, s the head height. Arms sway by sw."""
    def P(px, py): return (int((x+px*s)*8), int((y+py*s)*8))
    def limb(a, b, w0, w1):
        a, b = np.float32(a), np.float32(b); d = b-a; q = np.float32([-d[1], d[0]])/(np.hypot(*d)+1e-6)
        cv2.fillPoly(m, [np.int32([P(*v) for v in (a+q*w0, b+q*w1, b-q*w1, a-q*w0)])], 1., cv2.LINE_AA, 3)
        for c, w in ((a, w0), (b, w1)): cv2.circle(m, P(*c), int(w*s*8), 1., -1, cv2.LINE_AA, 3)
    def hand(c, a, k):
        u = np.float32([math.sin(a), -math.cos(a)]); v = np.float32([u[1], -u[0]])*k; c = np.float32(c)
        limb(c, c+u*.20, .125, .135)
        for j, ln in zip((-1.05, -.36, .33, 1.0), (.25, .33, .31, .24)): b = c+u*.24+v*j*.095; limb(b, b+(u+v*j*.16)*ln, .043, .033)
        limb(c+u*.06-v*.1, c+u*.2-v*.30, .05, .036)
    cv2.ellipse(m, P(0, -.47), (int(.37*s*8), int(.5*s*8)), 0, 0, 360, 1., -1, cv2.LINE_AA, 3)
    for e in (-1, 1): cv2.ellipse(m, P(e*.37, -.42), (int(.06*s*8), int(.12*s*8)), 0, 0, 360, 1., -1, cv2.LINE_AA, 3)
    limb((0, -.1), (0, .35), .19, .24)
    def poly(pts): cv2.fillPoly(m, [np.int32([P(*v) for v in pts])], 1., cv2.LINE_AA, 3)
    poly([(-.2, .1), (-.34, .3), (-.72, .44), (-.93, .66), (-1, 1.1), (-.95, 4), (.95, 4), (1, 1.1), (.93, .66), (.72, .44), (.34, .3), (.2, .1)])
    if hair == 1:                                                   # long hair
        cv2.ellipse(m, P(0, -.5), (int(.46*s*8), int(.56*s*8)), 0, 0, 360, 1., -1, cv2.LINE_AA, 3); poly([(-.46, -.5), (-.52, .1), (-.42, .55), (.42, .55), (.52, .1), (.46, -.5)])
    elif hair == 2:                                                 # cap
        poly([(-.4, -.55), (-.36, -.9), (-.15, -1.05), (.15, -1.05), (.36, -.9), (.41, -.62), (.74, -.58), (.72, -.5), (.38, -.5)])
    elif hair == 3: cv2.circle(m, P(.03, -1.08), int(.2*s*8), 1., -1, cv2.LINE_AA, 3)          # bun
    elif hair == 4:                                                 # messy crop
        poly([(-.42, -.45), (-.47, -.75), (-.36, -.8), (-.38, -1), (-.2, -.97), (-.12, -1.13), (.04, -1.0), (.18, -1.12), (.24, -.95), (.4, -.95), (.37, -.78), (.47, -.68), (.41, -.45)])
    if pose == 0: return
    for e in ((-1, 1) if pose == 2 else (1,) if pose in (1, 3) else (-1,)):
        el = (e*(1.06+.1*sw*e), -.12); wr = (e*.78+.34*sw, -1.22); a = .25*sw+e*.06
        limb((e*.74, .55), el, .19, .145); limb(el, wr, .145, .095)
        if pose == 3:                                               # phone torch held up
            limb(wr, (wr[0]+.02, wr[1]-.14), .11, .13); q = cv2.boxPoints(((float(x+(wr[0]+.05)*s), float(y+(wr[1]-.42)*s)), (.36*s, .70*s), 8*sw))
            cv2.fillPoly(m, [np.int32(q*8)], 1., cv2.LINE_AA, 3); lights.append((x+(wr[0]+.05)*s, y+(wr[1]-.60)*s, s))
        else: hand(wr, a, e)
def crowd(u, t):
    T = t+10.27; beat = ((T-10.31)/.473) % 1; hop = math.sin(math.pi*beat)**.8; kick = math.exp(-beat*5)
    sm = smoke()[int(200-70*t):int(200-70*t)+H, int(60+90*t):int(60+90*t)+W]
    haze = (.035+.30*sm**1.4)*(.35+1.1*np.exp(-(((xx-W*.62)/760)**2+((yy-610)/360)**2)))
    c = np.repeat(haze[..., None], 3, 2)
    for j, (x0, a0, sp, wd, red) in enumerate([(200, .34, 1.9, .050, 1), (560, .10, 2.5, .042, 0), (900, -.08, 2.1, .046, 1), (1260, -.36, 2.7, .05, 0)]):
        a = a0+.20*math.sin(T*sp+j*1.7); dy = yy+70; d = np.abs((xx-x0)*math.cos(a)-dy*math.sin(a))/(18+wd*dy*1.9)
        l = np.exp(-d**2*1.6)*np.exp(-dy/820)*(.42+.38*kick)*(.55+.75*sm); c += l[..., None]*(RED*1.25 if red else np.float32([.85, .85, .85]))
    for k, (n, s, y, tone, sp, bl) in enumerate([(19, 46, 742, .15, 21, 1.1), (12, 82, 850, .07, 33, .6), (7, 150, 1030, .012, 52, 0)]):
        m = np.zeros((H, W), np.float32); r = np.random.default_rng(40+k); li = []
        for i in range(-1, n+1):
            ph = r.uniform(0, 1); x = (i+.5+r.uniform(-.2, .2))*W/n; am = r.uniform(.55, 1.15); rise = (1-ease((t-.02-.05*ph)*4))*s*1.6
            pose = int(r.choice([0, 1, 2, 2, 3, 4], p=[.12, .2, .2, .13, .2, .15])); hp = math.sin(math.pi*((beat+.12*ph) % 1))**.8
            person(m, x+math.sin(T*3.1+ph*6)*s*.06, y+r.uniform(-.25, .35)*s-hp*sp*am+rise, s*r.uniform(.9, 1.1), pose, math.sin(T*6.6+ph*1.5)*.75, li, (i*3+k) % 5)
        if bl: m = cv2.GaussianBlur(m, (0, 0), bl)
        m = np.clip(m, 0, 1); gl = np.clip(blur(m, 10+4*k), 0, 1)*(.34+.25*kick); rim = cv2.GaussianBlur(cv2.warpAffine(m, np.float32([[1, 0, -2-2.2*k], [0, 1, -2-1.8*k]]), (W, H)), (0, 0), .8+.4*k)
        for l in (gl, rim*(.8 if k else .55)): l = l[..., None]; c = c*(1-l)+RED*l
        c = c*(1-m[..., None])+tone*m[..., None]
        for lx, ly, ls in li:                                        # torches: hot core, halo, short flare
            f = .8+.2*math.sin(T*13+lx); q = ((xx-lx)**2+(yy-ly)**2)/ls**2
            g = (1.3*np.exp(-q*130)+.50*np.exp(-q*9)+.16*np.exp(-q*1.1)+.35*np.exp(-np.abs(yy-ly)/ls*26-np.abs(xx-lx)/ls*1.1))*f
            c += g[..., None]*np.float32([.93, .97, 1])
    if t > .6: shards(c, t-.6, 77, (W*.6, 760))
    return c
crowd.cut = True

# ---------- timeline ----------
SHOTS = [
 (0.00, 1.77, clip('mir', 1.2, .5, .44, 1, .95)),
 (1.77, 2.70, cutaway('mir2', 1260, 1070, 'Музыка', 70, 300, 210, .9, 3, 230, True)),
 (2.70, 3.30, split('friends.jpg', .56, .70, .78, .02)),
 (3.30, 4.57, photo('mum.jpg', .5, .47, 1, .95, punch=(.43, .80))),
 (4.57, 5.70, clip('cam', 13.2, .5, .478, .95, .9)),
 (5.70, 6.57, cutaway('bow', 960, 1050, 'Начинания', 60, 250, 176, .85, 11)),
 (6.57, 7.73, split('melon.png', .52, .42, .78, .965, 830)),
 (7.73, 9.17, clip('cam', 4.9, .5, .452, .95, .93)),
 (9.17, 10.27, cutaway('mum', 860, 904, 'Кровь', 70, 250, 240, .95, 23)),
 (10.27, 11.63, crowd),
 (11.63, 13.42, clip('mir', 3.3, .5, .34, .95, .88)),
 (13.42, 14.35, photo('melon.png', .5, .42, .98, .92)),
 (14.35, 15.23, cutaway('friends', 1000, 930, 'Моя', 80, 330, 290, .8, 31)),
 (15.23, 16.07, clip('cam', 10.5, .5, .478, .93, .9)),
 (16.07, 16.95, photo('mum.jpg', .5, .47, .80, .78, bw=True)),
 (16.95, 20.0, photo('mum.jpg', .5, .47, .78, .86)),
]
# kinetic type: (start, end, font, size, x|None=centred, baseline, colour, [(t, word), ...])
L = 84
TYPE = [
 (0.09, 1.77, 'script', 116, None, 872, WHITE, [(.09, 'клянусь,')]),
 (0.87, 1.77, 'caps', 128, None, 995, WHITE, [(.87, 'ЧТО'), (1.13, ' МЕНЯ'), (1.47, ' СПАСЛА')]),
 (2.70, 3.30, 'grot', 126, L, 540, WHITE, [(2.70, 'и люди,')]), (3.00, 3.30, 'grot', 126, L, 656, WHITE, [(3.00, 'которые')]),
 (3.30, 3.73, 'grot', 170, L, 840, WHITE, [(3.30, 'были')]), (3.73, 4.57, 'grot', 250, L, 800, WHITE, [(3.73, 'были')]), (3.73, 4.57, 'grot', 250, L, 1010, WHITE, [(3.73, 'рядом.')]),
 (4.57, 5.70, 'grot', 128, L, 880, WHITE, [(4.57, 'поддерживали')]), (5.07, 5.70, 'grot', 128, L, 996, WHITE, [(5.07, 'все'), (5.40, ' мои')]),
 (6.57, 7.73, 'grot', 162, L-14, 530, INK, [(6.57, 'моя')]), (7.13, 7.73, 'grot', 162, L-14, 690, INK, [(7.13, 'семья,')]),
 (7.73, 9.17, 'grot', 128, L, 880, WHITE, [(7.73, 'люди,'), (8.03, ' в которых')]), (8.57, 9.17, 'grot', 128, L, 996, WHITE, [(8.57, 'течёт'), (8.90, ' моя')]),
 (10.27, 11.63, 'grot', 138, L, 200, WHITE, [(10.27, 'преданных')]), (10.87, 11.63, 'grot', 250, L-8, 428, WHITE, [(10.87, 'фанатов,')]), (11.27, 11.63, 'grot', 110, L, 550, WHITE, [(11.27, 'кстати,')]),
 (11.63, 13.42, 'script', 116, None, 822, WHITE, [(11.63, 'я'), (11.90, ' тоже'), (12.27, ' считаю')]), (12.63, 13.42, 'caps', 168, None, 1010, WHITE, [(12.63, 'СЕМЬЁЙ')]),
 (13.42, 14.35, 'gar', 46, None, 985, CREAM, [(13.42, 'Музыка и люди, которые были рядом')]),
 (15.23, 16.95, 'gar', 46, None, 985, CREAM, [(15.23, 'Музыка и люди, которые были рядом')]),
]
CUES = [3.73, 7.13, 10.87, 12.63]                                            # mid-shot light kicks
def draw_type(c, t):
    todo = []                                                        # shade everything first, then set the type on top
    for s, e, fn, sz, x, y, col, ws in TYPE:
        if not s <= t < e: continue
        tr = {'grot': -.045, 'caps': -.015, 'script': -.035}.get(fn, 0); whole = ''.join(w for _, w in ws if _ <= t)
        _, gl, w = glyphs(whole, fn, sz, tr); x0 = (W-w)/2 if x is None else x; idx = 0
        sh = np.zeros((H//4, W//4), np.float32); items = []
        for ts, wd in ws:
            if ts > t: break
            k = ease((t-ts)*7+.25)
            for ch in wd:
                m, p = glyph(ch, fn, sz); items.append((m, x0+gl[idx][1]-p, y-sz*1.3+(1-k)*sz*.10, k)); idx += 1
        if col != INK:                                               # soft local shade keeps white type readable
            cv2.rectangle(sh, (int(x0/4), int((y-sz*.62)/4)), (int((x0+w)/4), int((y-sz*.05)/4)), .66, -1)
            c *= (1-cv2.resize(cv2.GaussianBlur(sh, (0, 0), 5+sz/14), (W, H)))[..., None]
        todo += [(m, gx, gy, np.float32(col[::-1])/255, k) for m, gx, gy, k in items]
    for q in todo: put(c, *q)
@lru_cache(None)
def logo():
    m = Image.new('L', (W, H)); d = ImageDraw.Draw(m); f = ImageFont.truetype(f'{WORK}/fonts/{F["lob"]}.ttf', 250)
    d.text((W/2, 905), 'Моя семья', font=f, fill=255, anchor='ms')
    def sw(pts, w0):                                                 # calligraphic swash with swelling stroke
        p = np.float32(pts); n = 160
        for i in range(n+1):
            u = i/n; q = (1-u)**3*p[0]+3*u*(1-u)**2*p[1]+3*u*u*(1-u)*p[2]+u**3*p[3]; r = 1.5+w0*math.sin(math.pi*u)**1.3
            d.ellipse((q[0]-r, q[1]-r, q[0]+r, q[1]+r), fill=255)
    sw([(300, 965), (560, 1035), (900, 905), (1180, 960)], 6.5); sw([(1180, 960), (1260, 975), (1260, 915), (1205, 925)], 3)
    sw([(300, 965), (215, 940), (225, 890), (275, 905)], 3)
    a = np.array(m, np.float32)/255; return a, blur(a, 14)

dst = np.random.default_rng(5).random((60, 4))
def beam(t):
    """Window light: soft diagonal shafts drifting over the table, as in reference 1."""
    q = (xx*.82+yy*.57)/W; d = q-(.42+.05*math.sin(t*.8)); e = q-(.95+.04*math.sin(t*.6+1))
    return .50+.72*np.exp(-(d/.24)**2)+.30*np.exp(-(e/.09)**2)
WEAVE = (1+.055*np.sin(xx*math.pi/2+.4)*1.0+.055*np.sin(yy*math.pi/2+.4))[..., None]
def render(i):
    t = i/FPS+1e-4; n, (a, b, fn) = next((j, s) for j, s in enumerate(SHOTS) if s[0] <= t < s[1])
    cut = hasattr(fn, 'cut'); c = fn((t-a)/(b-a), t-a); r = np.random.default_rng(i)
    flat = 2.7 <= t < 3.3 or 6.57 <= t < 7.73; inv = 6.57 <= t < 7.73
    if not cut:
        g = c.mean(2, keepdims=True)
        if not inv: c = g+(c-g)*.86; c = c*np.float32([.90, .985, 1.05])          # warm, slightly faded print
        c = c+.3*(c*c*(3-2*c)-c)
        if not inv: c *= (beam(t) if not flat and n not in (4, 7, 13) else .7+.25*beam(t))[..., None]
    draw_type(c, t)
    # exposure: white-hot on the cut, quick settle, short dip to black before the next cut
    d = t-max([a]+[q for q in CUES if a <= q <= t]); amp = (.55 if cut else .5 if flat or d < t-a-1e-6 else 1.5)
    fl = amp*math.exp(-d/.075); left = b-t
    dip = 1. if left > .085 or b == DUR or n in (2, 15) else .30
    ex = (1+fl)*dip*(.975+.05*r.random())
    if b == DUR: ex *= 1-ease((t-19.1)/.8)**1.5
    if t >= 16.95:
        m, gl = logo(); k = ease((t-17.1)*2.2)
        if k > 0:
            wipe = np.clip((k*1.25*W-xx)/160, 0, 1); c *= (1-.35*k*np.clip(gl*1.3, 0, 1))[..., None]
            l = (gl*wipe*.75*k)[..., None]; c = c*(1-l)+np.float32([.10, .05, .62])*l
            l = (m*wipe)[..., None]; c = c*(1-l)+np.float32([.93, .96, 1])*l
    hot = np.clip(c*(1+fl)-.72, 0, 1); hal = blur(hot, 26, 8)          # halation, red as on film
    c = c*ex+hal*np.float32([.18, .28, .75])*((.45 if n not in (4, 6, 7, 13) else .15)+fl)*dip
    v = ((xx/W-.5)**2*1.1+(yy/H-.5)**2*1.3)
    if not inv: c *= (1-.5*np.clip(v, 0, 1))[..., None]
    if not inv: c *= WEAVE if cut else 1+(WEAVE-1)*.2
    for q in dst[:26]:                                               # drifting dust
        px = (q[0]*W+t*(q[1]-.5)*160) % W; py = (q[2]*H-t*30*q[3]) % H
        if q[3] > .35: cv2.circle(c, (int(px*8), int(py*8)), int(8*(.8+1.3*q[1])), (.62, .72, .8) if not inv else (.5, .5, .5), -1, cv2.LINE_AA, 3)
    if t > .15 and n not in (2, 6):                                  # frame counter, reference 2
        s = f'{n+1}/{len(SHOTS)}'; _, gl, w = glyphs(s, 'caps', 46, 0)
        for ch, gx in gl: m, p = glyph(ch, 'caps', 46); put(c, m, W-62-w+gx-p, 86-46*1.3, (.95, .95, .95), .92*min(1, ex))
    gr = r.normal(0, .05 if cut else .036, (H//2, W//2, 1)).astype(np.float32); c += cv2.resize(gr, (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
    return (np.clip(c, 0, 1)*255+.5).astype(np.uint8)

def chunk(a):
    k, lo, hi = a; p = f'{WORK}/p43_{k}.mp4'
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
        '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-threads', '1', '-preset', 'veryfast', '-crf', '20', '-maxrate', '18M', '-bufsize', '24M',
        '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', p], stdin=subprocess.PIPE)
    for i in range(lo, hi): ff.stdin.write(render(i).tobytes())
    ff.stdin.close(); assert ff.wait() == 0; return p
if __name__ == '__main__':
    with ProcessPoolExecutor(4) as ex:
        if '--still' in sys.argv:
            ts = [float(x) for x in sys.argv[sys.argv.index('--still')+1].split(',')]
            fr = [cv2.resize(f, (480, 360), interpolation=cv2.INTER_AREA) for f in ex.map(render, [round(x*FPS) for x in ts])]
            while len(fr) % 4: fr.append(fr[0]*0)
            cv2.imwrite(f'{WORK}/stills43.jpg', np.vstack([np.hstack(fr[j:j+4]) for j in range(0, len(fr), 4)])); sys.exit()
        n = int(DUR*FPS); q = 16; cuts = [n*k//q for k in range(q+1)]
        only = {int(v) for v in sys.argv[sys.argv.index('--parts')+1].split(',')} if '--parts' in sys.argv else set(range(q))
        list(ex.map(chunk, [(k, cuts[k], cuts[k+1]) for k in sorted(only)]))    # --parts 8,9 re-renders just those
        parts = [f'{WORK}/p43_{k}.mp4' for k in range(q)]
    open(f'{WORK}/l43.txt', 'w').write(''.join(f"file '{os.path.abspath(p)}'\n" for p in parts))
    subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{WORK}/l43.txt', '-i', f'{WORK}/audio.wav', '-map', '0:v', '-map', '1:a',
        '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-t', str(DUR), '-movflags', '+faststart', OUT])
