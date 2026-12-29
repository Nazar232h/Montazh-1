"""CRT-эдит 9:16. python3 edit.py ASSETS OUT.mp4 AUDIO.wav [--still t1,t2,..]
ASSETS: ph/*.jpg cut/*.png fonts/*.ttf vid/{stage,snow}.mp4"""
import sys, math, subprocess, os
import numpy as np, cv2
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont, ImageFilter
cv2.setNumThreads(1)
A, OUT, AUD = sys.argv[1:4]
W, H, FPS, DUR = 1080, 1920, 30, 19.0
N = int(DUR * FPS)
RED = (225, 12, 14)
# ---------- easing ----------
cl = lambda x, a=0., b=1.: max(a, min(b, x))
def pr(t, a, d): return cl((t - a) / d)
def out(x): return 1 - (1 - x) ** 4
def io(x): return 4*x**3 if x < .5 else 1 - (-2*x + 2)**3 / 2
def back(x): return 1 + 2.4*(x-1)**3 + 1.4*(x-1)**2
def hit(t, t0, k=9): return math.exp(-(t - t0) * k) if t >= t0 else 0.
def rnd(*k): return np.random.default_rng(abs(hash(k)) % 2**32)
HITS = [1.04, 2.02, 3.0, 3.24, 3.5, 3.76, 6.13, 6.76, 9.47, 9.85, 10.31, 11.52, 14.42, 15.12, 16.35, 17.32, 18.25]
BEATS = [0.12, .56, 1.04, 1.53, 2.02, 2.51, 2.95, 3.41, 3.88, 4.34, 4.83, 5.34, 5.8, 6.29, 6.76, 7.22, 7.64, 8.08, 8.57, 9.03, 9.5, 10.03, 10.57,
         11.03, 11.52, 11.98, 12.47, 12.96, 13.44, 13.96, 14.44, 14.93, 15.42, 15.88, 16.37, 16.83, 17.32, 17.88, 18.41]
def pulse(t): return max(hit(t, b, 7) for b in BEATS)
# ---------- assets ----------
def pm(i):  # premultiplied float BGRA
    i = i.astype(np.float32); i[..., :3] *= i[..., 3:] / 255; return i
def opaque(i): return np.dstack([i, np.full(i.shape[:2], 255, i.dtype)]).astype(np.float32)
PH, CUT, BG = {}, {}, {}
def load():
    for f in sorted(os.listdir(A + '/ph')):
        n = f[:-4]; i = cv2.imread(f'{A}/ph/{f}'); w = 1200
        i = cv2.resize(i, (w, round(i.shape[0]*w/i.shape[1])), interpolation=cv2.INTER_AREA); PH[n] = i
        if n in ('park', 'mega', 'tree1', 'tree2', 'water', 'mirror', 'class'):
            c = cv2.imread(f'{A}/cut/{n}.png', -1); c = cv2.resize(c, (w, i.shape[0]), interpolation=cv2.INTER_AREA)
            a = c[..., 3].astype(np.float32)
            a = np.clip((a - 90) * 255 / 130, 0, 255)          # убираем полупрозрачный мусор
            k, lab, st, _ = cv2.connectedComponentsWithStats((a > 20).astype(np.uint8))
            a[lab != 1 + np.argmax(st[1:, 4])] = 0
            CUT[n] = pm(np.dstack([i, a]))
            s = 6; sm = cv2.resize(i, None, fx=1/s, fy=1/s, interpolation=cv2.INTER_AREA)
            m = cv2.dilate((cv2.resize(a, sm.shape[1::-1]) > 15).astype(np.uint8), np.ones((9, 9)))
            f_ = cv2.GaussianBlur(cv2.inpaint(sm, m, 5, cv2.INPAINT_TELEA), (0, 0), 2)
            M = cv2.GaussianBlur(cv2.resize(m.astype(np.float32), (w, i.shape[0])), (0, 0), 6)[..., None]
            BG[n] = (i * (1 - M) + cv2.resize(f_, (w, i.shape[0]), interpolation=cv2.INTER_CUBIC) * M).clip(0, 255).astype(np.uint8)
VID = {}
def loadvid(name, a, b):
    c = cv2.VideoCapture(f'{A}/vid/{name}.mp4'); c.set(cv2.CAP_PROP_POS_FRAMES, int(a*30))
    for k in range(int(a*30), int(b*30)):
        ok, f = c.read()
        if not ok: break
        VID[name, k] = f
def vf(name, t):
    k = int(t*30)
    while (name, k) not in VID: k -= 1
    return VID[name, k]
# ---------- drawing ----------
def put(cv, im, cx, cy, s=1., rot=0., al=1., ax=.5, ay=.5, sy=None):
    """im: premult BGRA float; (ax,ay) — точка картинки, попадающая в (cx,cy)"""
    if al <= .003 or s <= 0: return
    h, w = im.shape[:2]; sy = s if sy is None else sy
    c, n = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    M = np.array([[c*s, -n*sy, 0], [n*s, c*sy, 0]], np.float32)
    M[:, 2] = np.array([cx, cy]) - M[:, :2] @ np.array([w*ax, h*ay])
    p = M[:, :2] @ np.array([[0, w, w, 0], [0, 0, h, h]]) + M[:, 2:]
    x0, y0 = np.floor(p.min(1)).astype(int); x1, y1 = np.ceil(p.max(1)).astype(int)
    x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, cv.shape[1]), min(y1, cv.shape[0])
    if x1 <= x0 or y1 <= y0: return
    M[:, 2] -= (x0, y0)
    if s < .45: # антиалиас при сильном уменьшении
        q = .5; im = cv2.resize(im, None, fx=q, fy=q, interpolation=cv2.INTER_AREA); M[:, :2] /= q
    r = cv2.warpAffine(im, M, (int(x1-x0), int(y1-y0)), flags=cv2.INTER_LINEAR)
    d = cv[y0:y1, x0:x1]; d *= 1 - r[..., 3:] * (al/255); d += r[..., :3] * al
def cover(cv, im, z=1., fx=.5, fy=.5, dx=0, dy=0, rot=0):
    if im.shape[2] == 3: im = opaque(im)
    h, w = im.shape[:2]; s = max(W/w, H/h) * z
    # fx,fy = фокус; держим картинку в пределах кадра
    cx = cl(W/2, W - w*s*(1-fx), w*s*fx) + dx; cy = cl(H/2, H - h*s*(1-fy), h*s*fy) + dy
    put(cv, im, cx, cy, s, rot, 1, fx, fy); return cx, cy, s
def parallax(cv, n, t, fx, fy, z0, z1, k, dx=0, dy=0, rot=0, warm=None):
    """фон и вырезанная фигура едут с разной скоростью"""
    z = z0 + (z1 - z0) * k
    cx, cy, s = cover(cv, BG[n], z, fx, fy, -dx*.5, -dy*.5)
    cv *= .86
    put(cv, CUT[n], cx + dx, cy + dy, s*(1.02 + .10*k), rot, 1, fx, fy)
FC = {}
def font(fam, sz, sub):
    k = fam, sz, sub
    if k not in FC: FC[k] = ImageFont.truetype(f'{A}/fonts/{fam}-{sub}.ttf', sz)
    return FC[k]
TC = {}
def word(txt, sz, col=(255, 255, 255), fam='pangolin', glow=1., shadow=1.):
    k = txt, sz, col, fam, glow, shadow
    if k in TC: return TC[k]
    f = font(fam, sz, 'latin' if txt.strip('.') == '' else 'cyrillic')
    b = f.getbbox(txt); p = 46
    m = Image.new('L', (b[2] + 2*p, int(sz*1.35) + 2*p)); ImageDraw.Draw(m).text((p, p), txt, font=f, fill=255)
    a = np.asarray(m, np.float32)/255
    sh = np.clip(cv2.GaussianBlur(a, (0, 0), 9)*1.5, 0, 1)*.6*shadow
    g = cv2.GaussianBlur(a, (0, 0), 14)*.75*glow
    c = np.array(col[::-1], np.float32)
    o = np.zeros(a.shape + (4,), np.float32)
    al = np.maximum(a, sh); o[..., 3] = al*255
    o[..., :3] = (a[..., None] + g[..., None]*(1 - a[..., None])) * c   # свечение аддитивно
    TC[k] = o; return o
def say(cv, t, t0, txt, x, y, sz, rot=0, col=(255, 255, 255), fam='pangolin', mode=0, end=99, dark=False, t_blur=0):
    """слово влетает с размытием и перелётом, дальше «кипит» на 10 к/с"""
    if t < t0 or t > end: return
    p = pr(t, t0, .26); e = back(p)
    b = rnd(txt, int(t*9)); jx, jy, jr = b.normal(0, 1.1, 3)
    im = word(txt, sz, col, fam, 0 if dark else 1, 0 if dark else 1)
    if mode == 0: ox, oy, s, r0 = 0, 50*(1-e), 1, 6*(1-e)
    elif mode == 1: ox, oy, s, r0 = -120*(1-e), 0, 1, -9*(1-e)
    else: ox, oy, s, r0 = 0, 0, 1 + 1.3*(1-out(p)), 0
    bl = (1-p)*14 + t_blur
    if bl > .7: im = cv2.GaussianBlur(im, (0, 0), bl*.6)
    f = pr(end, t, .16) if end < 90 else 1
    put(cv, im, x + ox + jx, y + oy + jy, s*(1 + .03*pulse(t)), rot + r0 + jr*.5, min(1, p*2.2)*f, 46/im.shape[1], .5)
def width(txt, sz, fam='pangolin'): return font(fam, sz, 'latin' if txt.strip('.') == '' else 'cyrillic').getlength(txt)
def rmask(w, h, r):
    m = Image.new('L', (w*2, h*2)); ImageDraw.Draw(m).rounded_rectangle((2, 2, w*2-3, h*2-3), r*2, fill=255)
    return np.asarray(m.resize((w, h), Image.LANCZOS), np.float32)
RM = {}
def crop(im, w, h, z=1., fx=.5, fy=.5):
    H0, W0 = im.shape[:2]; s = max(w/W0, h/H0)*z; cw, ch = w/s, h/s
    x = cl(W0*fx - cw/2, 0, W0-cw); y = cl(H0*fy - ch/2, 0, H0-ch)
    M = np.array([[s, 0, -x*s], [0, s, -y*s]], np.float32)
    return cv2.warpAffine(im, M, (w, h), flags=cv2.INTER_AREA if s < .6 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
def card(im, r=26, line=5, col=(40, 30, 28)):
    h, w = im.shape[:2]; k = h, w, r, line
    if k not in RM:
        o = rmask(w, h, r); i = np.zeros((h, w), np.float32)
        if line: i[line:h-line, line:w-line] = rmask(w-2*line, h-2*line, max(r-line, 1))
        RM[k] = o, (i if line else o)
    o, i = RM[k]; q = np.empty((h, w, 4), np.float32); a = i[..., None]/255
    q[..., :3] = (im*a + np.array(col)*(1-a))*(o[..., None]/255); q[..., 3] = o; return q
def polaroid(im, w=250, h=290):
    b = np.full((h+84, w+32, 3), (246, 250, 251), np.uint8); b[16:16+h, 16:16+w] = im
    q = card(b, 6, 0); s = np.zeros((h+84+80, w+32+80, 4), np.float32)
    s[52:52+h+84, 40:40+w+32, 3] = 120; s = cv2.GaussianBlur(s, (0, 0), 14)
    d = s[40:40+h+84, 40:40+w+32]; d *= 1 - q[..., 3:]/255; d += q; return s
def sticker(n, grow=9):
    c = CUT[n]; a = (c[..., 3] > 110).astype(np.uint8)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*grow+1,)*2)
    o = cv2.GaussianBlur(cv2.dilate(a, k).astype(np.float32), (0, 0), 1.3)
    r = np.empty_like(c); al = c[..., 3:]/255; r[..., :3] = c[..., :3] + 255*o[..., None]*(1-al); r[..., 3] = np.maximum(o*255, c[..., 3]); return r
def grad(im, col, amt=1.):
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32)[..., None]/255
    c = np.array(col, np.float32)
    r = 255*(c*g*1.25*(1-g**2.5) + g**2.5*g*np.array([1, .98, .85]))
    return (im*(1-amt) + r*amt).clip(0, 255).astype(np.uint8)
def stroke(cv, pts, col, th, al, seed, prog=1.):
    """карандашная линия: 2 дрожащих прохода"""
    pts = np.asarray(pts, np.float32); n = max(2, int(len(pts)*prog)); g = rnd(*seed)
    x0, y0 = np.maximum(pts.min(0).astype(int)-14, 0); x1, y1 = pts.max(0).astype(int)+14
    x1, y1 = min(x1, W), min(y1, H)
    if x1-x0 < 3 or y1-y0 < 3 or prog <= 0: return
    m = np.zeros((y1-y0, x1-x0), np.uint8)
    for i in range(2):
        q = pts[:n] + cv2.GaussianBlur(g.normal(0, 9, (n, 2)).astype(np.float32), (1, 9), 2.2) - (x0, y0)
        cv2.polylines(m, [np.round(q*8).astype(np.int32)], False, 255 if i == 0 else 150, th, cv2.LINE_AA, 3)
    a = m[..., None].astype(np.float32)*(al/255); d = cv[y0:y1, x0:x1]; d *= 1-a; d += a*np.array(col, np.float32)
_u = np.linspace(0, 2*math.pi, 60)
HEART = np.stack([16*np.sin(_u)**3, -(13*np.cos(_u)-5*np.cos(2*_u)-2*np.cos(3*_u)-np.cos(4*_u))], 1)/16
def heart(cv, x, y, s, rot, t, al=.55, col=(95, 95, 95), th=3, seed=0, prog=1.):
    c, n = math.cos(rot), math.sin(rot); stroke(cv, HEART @ np.array([[c, n], [-n, c]])*s + (x, y), col, th, al, ('h', seed, int(t*8)), prog)
def snow(cv, t, n, seed, al=.8, wind=260):
    g = rnd('sn', seed); q = g.random((n, 4)); m = np.zeros((H//2, W//2), np.float32)
    for x, y, z, p in q:
        z = .35 + z*z; X = ((x*W + t*wind*z) % (W+80) - 40)/2; Y = ((y*H + t*420*z + 20*math.sin(t*3+p*6)) % (H+80) - 40)/2
        cv2.line(m, (int(X), int(Y)), (int(X - wind*z*.018), int(Y - 420*z*.018)), .5+.5*p, max(1, int(z*4)), cv2.LINE_AA)
    cv += cv2.resize(cv2.GaussianBlur(m, (0, 0), 1.1), (W, H))[..., None]*255*al
# ---------- scenes ----------
def sceneA(cv, t):
    if t < 1.04:
        parallax(cv, 'tree2', t, .40, .58, 1.0, 1.12, out(pr(t, 0, 1.3)), dx=14*math.sin(t*3), rot=1.2*math.sin(t*4))
    elif t < 2.02:                      # три параллельные панели
        u = t - 1.04; cv[:] = (10, 8, 12)
        srcs = [vf('snow', 2.2+u), None, vf('stage', 1.5+u)]
        for i, s in enumerate(srcs):
            e = back(pr(u, i*.07, .34)); y = H/2 + (1-e)*(H+80)*(1 if i % 2 == 0 else -1)
            if s is None: s = BG['tree1']
            im = crop(s, 346, 1836, (1.0, 1.12, 1.0)[i]+.1*u, *[(.62+.03*u, .5), (.74, .4), (.42+.06*u, .5)][i])
            put(cv, card(im, 18, 6, (235, 240, 240)), W/2 + (i-1)*360, y + (14*math.sin(u*5+i)), 1, (i-1)*.6)
        e = back(pr(u, .16, .4)); c = CUT['tree1']   # фигура вылезает за рамку
        put(cv, c, W/2 + 5, H + 30 + (1-e)*1500, 1.36+.06*u, 1.5*math.sin(u*6), 1, .47, .965)
    elif t < 3.0:
        u = t - 2.02; k = out(pr(u, 0, 1.1))
        parallax(cv, 'mega', t, .46, .42, 1.55-.0*k, 1.12, k, dy=70*(1-k), dx=30*(1-k)); snow(cv, t, 130, 1, .75)
    else:
        i = min(3, sum(t >= x for x in (3.24, 3.5, 3.76))); u = t - (3.0, 3.24, 3.5, 3.76)[i]
        n, fx, fy = [('mirror', .52, .40), ('cafe', .48, .48), ('class', .55, .38), ('tree2', .36, .57)][i]
        z = 1 + .9*math.exp(-u*16) + u*.35
        cover(cv, PH[n], z*(1.0 if i < 3 else 1.75), fx, fy, dx=(1, -1, 1, -1)[i]*260*math.exp(-u*20), rot=(3, -3, 4, 0)[i]*math.exp(-u*10))
        if i == 3: cv[..., :2] *= .75
    s = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]; cv *= 1 - .55*np.clip((s-.55)/.45, 0, 1)
    dx = 6*math.sin(t*1.7)
    say(cv, t, .12, 'влюбиться', 90+dx, 1285, 116, -3, RED, mode=2, t_blur=.5+max(0, math.sin(t*9))*.8)
    say(cv, t, .62, 'в тебя', 655+dx, 1318, 84, 2)
    say(cv, t, 1.28, 'было', 85+dx, 1420, 112, -4, mode=1)
    say(cv, t, 1.81, 'проще', 365+dx, 1434, 84, 2)
    say(cv, t, 2.10, 'всего', 80+dx, 1560, 172, -2, mode=2)
    say(cv, t, 2.50, 'на свете', 540+dx, 1564, 100, 2, mode=1)
def eye(cv, t, op, cx, cy, w, h, al=1.):
    if op <= .01 or al <= 0: return
    im = crop(PH['eye'], w, h, 1.0+.05*math.sin(t*1.3), .47, .515).astype(np.float32)
    x = (np.arange(w)-w/2)/(w/2); y = np.abs(np.arange(h)-h/2)[:, None]/(h/2)
    m = np.clip((op*np.sqrt(np.clip(1-x**2, 0, 1))[None] - y)/.16, 0, 1)**1.5
    put(cv, np.dstack([im*m[..., None], np.zeros(m.shape)]).astype(np.float32), cx, cy, 1, 0, al)  # аддитивно (screen)
def sceneB(cv, t):
    # глаз открывается в темноте, моргает; потом профиль в капюшоне, глаз — внутри чёрного силуэта
    op = out(pr(t, 5.12, .35)) * (1 - pr(t, 5.68, .1))
    if op > .01: eye(cv, t, op, W/2, 1230, 1180, 1000, .92)
    if t > 5.78:
        e = out(pr(t, 5.78, 1.1)); im = PH['hood']; h = im.shape[0]
        g = np.clip((im.astype(np.float32)-14)*1.75, 0, 255)
        ramp = np.clip((np.arange(1200)-40)/260, 0, 1)*np.clip((1200-np.arange(1200))/120, 0, 1)
        q = np.zeros((h, 1200, 4), np.float32); q[..., :3] = g*ramp[None, :, None]*np.array([1.06, 1, .96]); q[..., 3] = 255*ramp
        put(cv, q, W/2+190 + 260*(1-e) + 8*math.sin(t*2), H/2+30, 1.16 + .06*pr(t, 5.8, 1.8), 0, min(1, e*1.3))
        o2 = out(pr(t, 6.62, .4))*(1 - pr(t, 7.12, .07)*(1-pr(t, 7.2, .1)))
        eye(cv, t, o2, 770, 720, 540, 330, .85)
        for i in range(40):               # искры-пылинки
            g_ = rnd('d', i).random(4); x = (g_[0]*W + t*30*(g_[2]-.5)) % W; y = (g_[1]*H - t*50*g_[2]) % H
            cv2.circle(cv, (int(x), int(y)), 1+int(g_[3]*2), (150, 170, 190), -1, cv2.LINE_AA)
    e1 = 5.76; s = 5.12
    lift = 330*io(pr(t, 4.98, .3))
    say(cv, t, 4.05, 'ничто', 170, 850-lift, 108, -2, end=e1)
    say(cv, t, 4.27, 'для меня', 490, 854-lift, 108, 1, end=e1)
    say(cv, t, 4.68, 'не имеет', 165, 990-lift, 168, -1, mode=2, end=e1)
    say(cv, t, 5.15, 'значение', 500, 1110-lift, 92, 2, mode=1, end=e1)
    say(cv, t, 5.84, 'только', 590, 1290, 132, -3, mode=1)
    say(cv, t, 6.13, 'ты', 660, 1465, 220, 2, RED, mode=2, t_blur=2.5*hit(t, 6.76, 5))
BX, BY = 1300, 1900   # смещение второй карточки на доске
STK = {}; POL = {}; CY = 720
def sceneC(cv, t):
    cv[:] = (240, 249, 250)
    p = io(pr(t, 10.98, .72)); z = .90 + .08*pr(t, 7.6, 3.2) - .16*math.sin(math.pi*p) + .06*pr(t, 11.7, 1)*p
    drift = 10*math.sin(t*1.4)
    X = lambda x, d=1.: W/2 + (x - W/2 - BX*p*d)*z + drift*d
    Y = lambda y, d=1.: H/2 + (y - H/2 - BY*p*d)*z + 6*math.sin(t*1.9)*d
    for i in range(46):                       # сердечки в разных слоях глубины
        g = rnd('hh', i).random(6); d = .5 + .9*g[2]
        x = -300 + g[0]*3000; y = -300 + ((g[1]*4400 + (t-7.5)*(60+110*g[3])) % 4400)
        heart(cv, X(x, d), Y(y, d), (20+34*g[4])*z, (g[5]-.5)*1.1+.2*math.sin(t*2+i), t, .28+.4*g[2], (110, 105, 105) if i % 5 else (30, 25, 215), 3, i)
    # карточка 1 — парк, фигура-стикер вылезает из рамки
    e = back(pr(t, 7.55, .4)); hw, hh = 900, 820; rot = -1.6 + .8*math.sin(t*1.1)
    c = card(crop(BG['park'], hw, hh, 1.05+.05*math.sin(t), .5, .42), 30, 7)
    put(cv, c, X(W/2), Y(CY), z*e, rot)
    k = STK['park']; f = back(pr(t, 7.78, .38)); st = 1.12*(1+.018*pulse(t))
    if f > 0:
        lim = Y(CY+hh/2-7)                 # низ фигуры обрезан рамкой карточки
        yb = int(cl(lim-2, 0, H))
        if yb > 0: put(cv[:yb], k, X(W/2+15), Y(CY+hh/2+210), st*z*(.7+.3*f), rot + 1.8*math.sin(int(t*8)*1.7), min(1, f*1.5), .53, .97)
    D = (70, 62, 60); g1, g2 = 80, 90
    for t0, s, pre, y, sz, r in [(7.72, 'я любил', '', 1240, g1, -1), (8.06, 'тебя', 'я любил', 1240, g1, 1), (8.36, 'в день', 'я любилтебя', 1240, g1, -1),
                                 (8.57, 'нашей', '', 1345, g2, 1), (8.87, 'первой встречи', 'нашей', 1348, g2, -1)]:
        x = X(105) + (width(pre, sz) + 26*(1 + pre.count('илт')) if pre else 0)
        if x > -900: say(cv, t, t0, s, x, Y(y), sz, r, D, mode=0, dark=True)
    if t > 9.13 and p < 1: # подчёркивание
        xs = np.linspace(X(105)+width('нашей', g2)+30, X(105)+width('нашей', g2)+width('первой встречи', g2)+30, 40)
        stroke(cv, np.stack([xs, Y(1418+7*np.sin(xs*.03))], 1), (20, 15, 215), 7, .85, ('u', int(t*8)), pr(t, 9.13, .3))
    # полароиды шлёпаются по битам
    for i, (n, t0, x, y, r) in enumerate([('cafe', 9.47, 150, 330, -11), ('class', 9.85, 935, 390, 9), ('mirror', 10.31, 235, 1610, -7), ('tree1', 10.54, 560, 1650, 4), ('water', 10.8, 880, 1600, -5)]):
        if t >= t0 and p < 1:
            q = out(pr(t, t0, .2)); put(cv, POL[n], X(x), Y(y), z*(1.9-.9*q), r + (1-q)*25 + .8*math.sin(t*3+i), min(1, q*2))
    # карточка 2 — «сейчас», живое видео
    if t > 10.95:
        cx, cy = BX+W/2, BY+950
        im = crop(vf('stage', 11.6 + (t-11.0)), 800, 940, 1.02+.05*pulse(t), .5, .5)
        put(cv, card(im, 34, 7), X(cx), Y(cy), z, 1.4+.8*math.sin(t*1.3))
        e = back(pr(t, 11.66, .3))
        if e > 0: put(cv, card(crop(vf('snow', 4+(t-11.6)), 290, 420, 1.0, .5, .55), 20, 6), X(cx-330), Y(cy+490), z*e, -6+math.sin(t*2))
        e = back(pr(t, 11.96, .3))
        if e > 0: put(cv, STK['mega'], X(cx+300), Y(cy+830), z*.62*e, 3*math.sin(int(t*8)*1.7), 1, .45, .97)
        for t0, s, x, y, sz in [(11.12, 'я', 130, 205, 100), (11.24, 'люблю тебя', 205, 210, 112), (11.52, 'сейчас', 130, 365, 190)]:
            say(cv, t, t0, s, X(BX+x), Y(BY+y), sz, -1, D if s != 'сейчас' else RED, mode=2 if s == 'сейчас' else 0, dark=True)
        heart(cv, X(BX+880), Y(BY+350), 82*z*(1+.18*pulse(t)), .15, t, .9, (20, 15, 215), 8, 99, pr(t, 11.8, .3))
    fl = 1 - pr(t, 7.5, .3); cv *= 1 - fl*.85
WG = {}; Q = 248
STRIP = ['tree2', 'park', 'mirror', 'mega', 'cafe', 'tree1', 'class', 'hood']
def sceneD(cv, t):
    u = pr(t, 13.3, 2.4)
    if 17.78 <= t < 18.22:                  # финальная очередь кадров
        i = int((t-17.78)*30)//3; n = ['park', 'tree1', 'cafe', 'mega', 'mirror'][min(i, 4)]
        fx, fy = dict(park=(.55, .45), tree1=(.44, .58), cafe=(.45, .48), mega=(.46, .43), mirror=(.52, .4))[n]
        cover(cv, WG[n], 1.15+.1*(i % 2), fx, fy, dx=(-1)**i*18); cv *= .75
    elif u > 0:
        z = 1.17 + .10*pr(t, 13.3, 5.5) + .03*hit(t, 14.42, 5)
        cx, cy, s = cover(cv, WG['bg'], z, .44, .575)
        cv *= .55 + .1*math.sin(t*.9)
        # вода «дышит»
        put(cv, WG['cut'], cx + 10*math.sin(t*.8), cy + 7*math.sin(t*1.5), s*(1.0+.05*pr(t, 13.3, 5)), .8*math.sin(t*.9), .95, .44, .575)
        yy = np.arange(H, dtype=np.float32)[:, None]; xx = np.arange(W, dtype=np.float32)[None]
        w = np.clip((yy-1080)/300, 0, 1)*7
        cv[:] = cv2.remap(cv, xx + w*np.sin(yy*.035+t*3.2) + 0*yy, yy + w*.6*np.sin(xx*.012+t*2.1), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        # параллельные плёнки по бокам, бегут навстречу
        e = out(pr(t, 15.6, .6))*(1-out(pr(t, 17.45, .35)))
        if e > 0:
            for sd in (0, 1):
                sp = (t-15.6)*330 + 900*pr(t, 17.0, .8)**2; off = (sp if sd == 0 else -sp) % (Q*8)
                x = 112 - 330*(1-e) if sd == 0 else W-112 + 330*(1-e)
                for j in range(-1, 9):
                    y = j*Q + off - (Q*4 if sd == 0 else 0)
                    for y_ in (y, y-Q*8, y+Q*8):
                        if -200 < y_ < H+200: put(cv, WG['s', (j+sd*3) % 8], x, y_, .75, -2 if sd == 0 else 2, .92)
        cv *= u
        for i in range(36):                  # кольца-боке
            g = rnd('r', i).random(6); a = pr(t, 13.6+g[5]*1.8, 1)*(.35+.4*g[3])
            x = (g[0]*W + 40*math.sin(t*.7+i)); y = (g[1]*H - t*(25+60*g[2])) % H; r = int(8+22*g[2]*(1+.4*pulse(t)))
            lay = cv[max(0, int(y)-40):int(y)+40, max(0, int(x)-40):int(x)+40]
            if min(lay.shape[:2]) > 5:
                m = np.zeros(lay.shape[:2], np.float32); cv2.circle(m, (int(x)-max(0, int(x)-40), int(y)-max(0, int(y)-40)), min(r, 34), 1., 3+int(3*g[4]), cv2.LINE_AA)
                lay += cv2.GaussianBlur(m, (0, 0), 1.4)[..., None]*a*np.array([225, 200, 60] if i % 3 else [230, 80, 60], np.float32)
        snow(cv, t*.35, 70, 7, .28*u, 90)
    F = 'montserrat'; s = 1
    up = -20*io(pr(t, 14.25, .3)); b = 2.2*pr(t, 14.3, .4)
    c = lambda txt, sz: W/2 - width(txt, sz, F)/2
    say(cv, t, 12.72, 'и буду', c('и буду', 84), 1105-up, 84, 0, fam=F, t_blur=b)
    say(cv, t, 13.10, 'любить', c('любить', 96), 1188-up, 96, 0, RED, fam=F, mode=2, t_blur=b*.6)
    say(cv, t, 14.38, 'до конца', c('до конца', 146), 1345, 146, 0, fam=F, mode=2)
    x = c('своих дней', 92)
    say(cv, t, 15.10, 'своих', x, 1488, 92, 0, fam=F); say(cv, t, 15.60, 'дней', x+width('своих', 92, F)+28, 1488, 92, 0, fam=F)
    xe = x + width('своих', 92, F) + 36 + width('дней', 92, F)
    for i, q in enumerate((16.14, 16.35, 16.83)): say(cv, t, q, '.', xe+i*34, 1488, 92, 0, fam=F)
# ---------- CRT ----------
def prep():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32); u = (x-W/2)/(W/2); v = (y-H/2)/(H/2); r2 = u*u+v*v
    k = 1 + .055*r2 + .02*r2*r2; sc = 1.0
    P['mx'] = (u*k*sc)*W/2 + W/2; P['my'] = (v*k*sc)*H/2 + H/2
    d = np.maximum(np.abs(u*k), np.abs(v*k)); e = 40/W
    qx = np.clip(np.abs(u*k)-(1-.09), 0, None)/.09; qy = np.clip(np.abs(v*k)-(1-.0506), 0, None)/.0506
    P['mask'] = np.clip((1-np.hypot(qx, qy))/.05, 0, 1)[..., None]
    P['vig'] = np.clip(1.06-.34*r2**1.3, 0, 1.1)[..., None]
    P['scan'] = (.90+.10*np.cos(np.arange(H)*2*math.pi/4))[:, None, None].astype(np.float32)
    g = rnd('grain'); P['grain'] = [cv2.GaussianBlur(g.normal(0, 1, (H, W)).astype(np.float32), (0, 0), .8)*13 for _ in range(6)]
P = {}
CUTS = [1.04, 2.02, 3.0, 3.24, 3.5, 3.76, 4.03, 7.5, 12.68, 17.78, 18.22]
def crt(f, t, n):
    g = max([hit(t, c, 14) for c in CUTS] + [0]); g = g if g > .06 else 0
    # тряска + пульс
    r = rnd('shk', n); a = 16*max(hit(t, h, 11) for h in HITS); z = 1 + .018*pulse(t) + .03*max(hit(t, h, 9) for h in HITS)
    M = np.array([[z, 0, W/2*(1-z)+r.normal(0, 1)*a], [0, z, H/2*(1-z)+r.normal(0, 1)*a]], np.float32)
    f = cv2.warpAffine(f, M, (W, H), borderMode=cv2.BORDER_REPLICATE)
    if g:                                  # глитч: сдвиг строк
        off = np.zeros(H, np.float32)
        for _ in range(7):
            y = int(r.integers(0, H)); off[y:y+int(r.integers(12, 110))] = r.normal(0, 90)*g
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); f = cv2.remap(f, xx+off[:, None], yy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    ca = int(round(2 + 16*g + 5*max(hit(t, h, 8) for h in HITS)))
    f = np.dstack([np.roll(f[..., 0], ca, 1), f[..., 1], np.roll(f[..., 2], -ca, 1)])
    f = np.clip(f, 0, 330)
    s = cv2.resize(f, (W//4, H//4), interpolation=cv2.INTER_AREA)
    b = cv2.GaussianBlur(np.clip(s-90, 0, None), (0, 0), 7)
    f += cv2.resize(b, (W, H))*.42
    f *= P['scan']; f += P['grain'][n % 6][..., None]*(.55+.45*(f.mean(2, keepdims=True)/255))
    ry = (t*230) % (H+300) - 150; f *= (1+.05*np.exp(-((np.arange(H)-ry)/70)**2))[:, None, None].astype(np.float32)
    f = cv2.remap(f, P['mx'], P['my'], cv2.INTER_LINEAR)*P['mask']*P['vig']
    # экран покачивается в 3D
    sx = 1; kz = .955 + .02*math.sin(t*.8)
    if t < 1.2: kz *= .72 + .28*out(pr(t, .05, 1.1))
    sy = kz; sx = kz
    if t < .22: q = pr(t, .03, .19); sx *= out(min(1, q*2.2)); sy *= max(.006, q**3); f = f + 255*(1-q)
    if t > 18.62: q = pr(t, 18.62, .24); sy *= max(.005, (1-q)**3); sx *= 1 if q < .6 else max(.002, 1-(q-.6)/.4); f = f + 230*q*P['mask']
    ax, ay = .028*math.sin(t*1.1+.6), .02*math.sin(t*.9)
    src = np.float32([[0, 0], [W, 0], [W, H], [0, H]]); dst = []
    for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        d = 1 + ax*x + ay*y; dst.append((W/2 + x*W/2*sx/d, H/2 + y*H/2*sy/d))
    f = cv2.warpPerspective(f, cv2.getPerspectiveTransform(src, np.float32(dst)), (W, H), flags=cv2.INTER_LINEAR)
    h = cv2.GaussianBlur(cv2.resize(f, (W//8, H//8), interpolation=cv2.INTER_AREA), (0, 0), 9)   # ореол вокруг кинескопа
    f = f + cv2.resize(h, (W, H))*.22
    if t > 18.86: f *= 1-pr(t, 18.86, .1)
    return f.clip(0, 255).astype(np.uint8)
def frame(n):
    t = n/FPS + 1e-4; cv = np.zeros((H, W, 3), np.float32)
    (sceneA if t < 4.03 else sceneB if t < 7.5 else sceneC if t < 12.68 else sceneD)(cv, t)
    return crt(cv, t, n)
def setup():
    load(); prep(); loadvid('stage', 1.4, 2.8); loadvid('stage', 11.5, 13.6); loadvid('snow', 2.1, 6)
    for n in ('park', 'mega'): STK[n] = sticker(n)
    for n, fx, fy in (('cafe', .5, .48), ('class', .6, .4), ('mirror', .48, .36), ('tree1', .44, .57), ('water', .32, .48)): POL[n] = polaroid(crop(PH[n], 250, 290, 1.7 if n in ('tree1', 'water') else 1.15, fx, fy))
    T = (1.0, .78, .12)
    WG['bg'] = grad(BG['water'], T); c = CUT['water'].copy(); a = c[..., 3:]
    fade = np.clip((1010-np.arange(c.shape[0]))/70, 0, 1)[:, None, None]
    c[..., :3] = grad(PH['water'], T).astype(np.float32)*a/255*.82; WG['cut'] = (c*fade.astype(np.float32))
    for n in ('park', 'tree1', 'cafe', 'mega', 'mirror'): WG[n] = grad(PH[n], T, .8)
    foc = dict(tree2=(.36, .57), park=(.53, .42), mirror=(.52, .4), mega=(.46, .44), cafe=(.45, .5), tree1=(.44, .57), hood=(.3, .45)); foc['class'] = (.6, .4)
    for i, n in enumerate(STRIP): WG['s', i] = card(grad(crop(PH[n], 270, 310, 1.45 if n in ('tree1', 'tree2', 'mega', 'park') else 1.05, *foc[n]), T, .6), 14, 5, (190, 180, 120))
if __name__ == '__main__':
    os.environ.setdefault('PYTHONHASHSEED', '0')
    setup()
    if '--still' in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index('--still')+1].split(',')]
        with Pool(4) as p: im = p.map(frame, [int(x*FPS) for x in ts])
        im = [cv2.resize(i, (270, 480), interpolation=cv2.INTER_AREA) for i in im]
        for i, x in zip(im, ts): cv2.putText(i, f'{x:.2f}', (4, 14), 0, .5, (0, 255, 0), 1)
        while len(im) % 7: im.append(im[0]*0)
        cv2.imwrite(OUT, np.vstack([np.hstack(im[k:k+7]) for k in range(0, len(im), 7)])); sys.exit()
    ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', AUD, '-c:v', 'libx264',
        '-preset', 'fast', '-b:v', '10M', '-maxrate', '14M', '-bufsize', '20M', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-t', str(DUR), '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
    with Pool(4) as p:
        for f in p.imap(frame, range(N), chunksize=4): ff.stdin.write(f.tobytes())
    ff.stdin.close(); sys.exit(ff.wait())
