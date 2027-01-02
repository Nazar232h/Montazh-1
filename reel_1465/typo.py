"""Типографика: блоки слов, выключенные по ширине; сталь/золото/красный с фаской; белая вспышка слова; рукописный акцент."""
from engine import *
FONT['bad'] = ('bad.ttf', None)
MAT = {'s': ((238, 241, 248), (118, 126, 146)), 'r': ((255, 46, 58), (128, 6, 20)), 'g': ((255, 226, 160), (158, 104, 38)), 'd': ((120, 124, 134), (52, 54, 62))}
TOP, BOT = set('ЙЁ'), set('ҚҢЦЩДУ')

class Wd:
    def __init__(s, txt, t, m='s', track=.05): s.s, s.t, s.m, s.k = txt, t, m, track

@functools.lru_cache(500)
def mask(s, h, track):
    """Маска слова с высотой прописных = h; возвращает (маска, запас сверху)."""
    F = font('cond', 240); cap = F.getbbox('Н'); ch = cap[3]-cap[1]
    x, pos = 0, []
    for c in s: pos.append(x); x += F.getlength(c)+track*ch
    x -= track*ch; up, dn = int(.42*ch), int(.32*ch)
    im = Image.new('L', (int(x)+4, ch+up+dn), 0); d = ImageDraw.Draw(im)
    for c, p in zip(s, pos): d.text((p+1, up-cap[1]), c, font=F, fill=255)
    k = h/ch; return np.array(im.resize((max(1, int(im.width*k)), max(1, int(im.height*k))), Image.LANCZOS)), int(up*k)

@functools.lru_cache(200)
def aspect(s, track): return mask(s, 200, track)[0].shape[1]/200

@functools.lru_cache(400)
def metal(s, h, track, mat):
    """Слой с фаской, градиентом, торцом и мягкой тенью -> (слой, pad, запас сверху)."""
    m, up = mask(s, h, track); p = 46; m = cv2.copyMakeBorder(m, p, p, p, p, cv2.BORDER_CONSTANT, value=0)
    a = m.astype(np.float32)/255; hi, lo = (np.float32(c[::-1]) for c in MAT[mat])
    y = np.clip((np.arange(m.shape[0])-p-up)/max(h, 1), 0, 1); g = np.clip(.5+.5*np.cos(y*np.pi*1.15), 0, 1)**.9; g = g[:, None, None]
    f = np.broadcast_to(lo*(1-g)+hi*g, (*m.shape, 3)).astype(np.float32)
    b = cv2.GaussianBlur(a, (0, 0), max(1.2, h*.011)); e = cv2.Sobel(b, cv2.CV_32F, 1, 0)*.55+cv2.Sobel(b, cv2.CV_32F, 0, 1)*.83
    f = np.clip(f+e[..., None]*75, 0, 255)       # блик сверху-слева, тень снизу-справа
    o = np.zeros((*m.shape, 4), np.float32); o[..., 3] = cv2.GaussianBlur(np.roll(a, (int(h*.05)+4, int(h*.03)+3), (0, 1)), (0, 0), 9)*190
    for i in range(max(3, int(h*.035)), 0, -1):
        r = np.roll(a, (i, i), (0, 1))[..., None]; o = o*(1-r)+np.dstack([np.broadcast_to(lo*.42, f.shape), np.full(m.shape, 255, np.float32)])*r
    o = o*(1-a[..., None])+np.dstack([f*a[..., None], a*255]); return np.clip(o, 0, 255).astype(np.uint8), p, up

@functools.lru_cache(400)
def white(s, h, track):
    m, _ = mask(s, h, track); m = cv2.copyMakeBorder(m, 46, 46, 46, 46, cv2.BORDER_CONSTANT, value=0); return np.dstack([m]*4)

def _ov(n):
    w = [n] if isinstance(n, Wd) else [i for i in n if isinstance(i, Wd)]
    return (.28 if any(set(x.s) & TOP for x in w) else 0), (.2 if any(set(x.s) & BOT for x in w) else 0)
GAP, WGAP = 20, 46
def solve(n):
    """Ширина узла как линейная функция высоты: w = a*h + b."""
    if isinstance(n, Wd): return aspect(n.s, n.k), 0.
    if isinstance(n, list):
        q = [solve(i) for i in n]; return sum(x[0] for x in q), sum(x[1] for x in q)+WGAP*(len(n)-1)
    sa = sb = 0.
    for i, r in enumerate(n):
        a, b = solve(r); u, d = _ov(r); k = 1+(u if i else 0)+(d if i < len(n)-1 else 0); sa += k/a; sb += k*b/a
    return 1/sa, (sb-GAP*(len(n)-1))/sa
def place(n, x, y, h, out):
    if isinstance(n, Wd): out.append((n, x, y, h)); return
    if isinstance(n, list):
        for i in n: a, b = solve(i); place(i, x, y, h, out); x += a*h+b+WGAP
        return
    a, b = solve(n); w = a*h+b
    for i, r in enumerate(n):
        ra, rb = solve(r); rh = (w-rb)/ra; u, d = _ov(r); y += u*rh if i else 0; place(r, x, y, rh, out); y += rh*(1+(d if i < len(n)-1 else 0))+GAP

_L = {}
def lock(cv, t, key, tree, x, y, w, maxh=None, tilt=(0, 0, 0), push=.035, cool=.28, a=1.):
    """Типографский блок с центром (x,y) и шириной w. Кортеж = столбец, список = строка, Wd = слово."""
    if key not in _L:
        A, B = solve(tree); h = (w-B)/A
        if maxh and h > maxh: h = maxh; w = A*h+B
        o = []; place(tree, 0, 0, h, o); _L[key] = (o, w, h, min(q[0].t for q in o))
    o, bw, bh, t0 = _L[key]
    if t < t0-1e-6: return
    M = max(130, int(.62*max(q[3] for q in o))); C = np.zeros((int(bh)+2*M, int(bw)+2*M, 4), np.float32)
    for wd, wx, wy, hh in o:
        u = t-wd.t
        if u < -1e-6: continue
        L, p, up = metal(wd.s, int(hh), wd.k, wd.m); q = math.exp(-max(0, u-.1)/cool*2.2)
        L = L.astype(np.float32)
        if q > .02: L = L*(1-q)+np.maximum(L, white(wd.s, int(hh), wd.k))*q   # слово загорается белым и остывает
        off = int((1-ease(u/.2))*hh*.55)
        if u < .1: L = cv2.blur(L, (1, int(3+(1-ease(u/.2))*hh*.5) | 1))*min(1, .45+u*8)
        X, Y = int(M+wx-p), int(M+wy-p-up+off); y0, x0 = max(0, Y), max(0, X); y1, x1 = min(C.shape[0], Y+L.shape[0]), min(C.shape[1], X+L.shape[1])
        if y1 <= y0 or x1 <= x0: continue
        S = L[y0-Y:y1-Y, x0-X:x1-X]; R = C[y0:y1, x0:x1]; R *= 1-S[..., 3:]/255; R += S
    z = 1+push*(t-t0)+.12*(1-ease((t-t0)/.25)); rx, ry, rz = [math.radians(v) for v in tilt]; f = 1500.
    R = cv2.Rodrigues(np.float64([rx, 0, 0]))[0] @ cv2.Rodrigues(np.float64([0, ry*(1+.12*(t-t0)), 0]))[0] @ cv2.Rodrigues(np.float64([0, 0, rz]))[0]
    ch, cw = C.shape[:2]; src = np.float32([[0, 0], [cw, 0], [cw, ch], [0, ch]]); P = np.hstack([src-(cw/2, ch/2), np.zeros((4, 1))])*z @ R.T
    dst = np.float32([[x+X*f/(f+Z), y+Y*f/(f+Z)] for X, Y, Z in P])
    O = cv2.warpPerspective(C, cv2.getPerspectiveTransform(src, dst), (W, H), flags=cv2.INTER_LINEAR)*a
    cv *= 1-np.clip(O[..., 3:]/255, 0, 1); cv += O[..., :3]

def ghost(cv, t, t0, s, y, h, col=(226, 14, 34), a=.78, w=1400, track=.16, push=.05):
    """Гигантское слово ЗА человеком: полупрозрачная заливка + светлая кромка."""
    if t < t0: return
    m, up = mask(s, 300, track); m = m[max(0, up-(110 if set(s) & TOP else 0)):up+300+(80 if set(s) & BOT else 0)]
    k = w/m.shape[1]; hh = h*m.shape[0]/300; e = ease((t-t0)/.25); z = 1+push*(t-t0)+.25*(1-e)
    g = cv2.warpAffine(m, np.float32([[k*z, 0, W/2-w*z/2], [0, hh/m.shape[0]*z, y-hh*z/2]]), (W, H), flags=cv2.INTER_LINEAR).astype(np.float32)/255
    q = math.exp(-max(0, t-t0-.06)/.12); edge = np.clip(g-np.roll(g, (3, 3), (0, 1)), 0, 1)[..., None]; g = g[..., None]*a*e
    lum = cv.mean(2, keepdims=True)/255; cv *= 1-g; cv += np.float32(col[::-1])*(.5+.9*lum)*g+255*(edge*.35*e+g*q*.7)

@functools.lru_cache(60)
def _script(s, h, col):
    F = font('bad', 260); b = F.getbbox(s); im = Image.new('L', (b[2]-b[0]+80, b[3]-b[1]+80), 0)
    ImageDraw.Draw(im).text((40-b[0], 40-b[1]), s, font=F, fill=255, stroke_width=4, stroke_fill=255)
    r = F.getbbox('хан'); k = h*.56/(r[3]-r[1]); m = np.array(im.resize((int(im.width*k), int(im.height*k)), Image.LANCZOS)).astype(np.float32); m = cv2.copyMakeBorder(m, 30, 30, 30, 30, cv2.BORDER_CONSTANT, value=0)
    gl = cv2.GaussianBlur(m, (0, 0), 12)*.55; sh = cv2.GaussianBlur(np.roll(m, (5, 4), (0, 1)), (0, 0), 5)*.6; c = np.float32(col[::-1])/255; a = m[..., None]/255
    o = np.dstack([gl[..., None]*c*.6, np.maximum(gl*.3, sh)])*(1-a)+np.dstack([m[..., None]*c, m]); return o.clip(0, 255).astype(np.uint8)
def script(cv, t, t0, s, x, y, h=120, col=(255, 44, 56), r=-6, dur=.3):
    """Рукописная строка, «пишется» слева направо."""
    if t < t0: return
    L = _script(s, h, col); p = min(1, (t-t0)/dur)
    if p < 1: L = (L*np.clip((p*1.15-np.linspace(0, 1, L.shape[1]))*9, 0, 1)[None, :, None]).astype(np.uint8)
    put(cv, L, x, y, 1+.03*(t-t0), r)

@functools.lru_cache(30)
def _segs(c): return sorted(glob.glob(f'{WORK}/seg/{c}_*.png'))
@functools.lru_cache(30)
def _sing(c, i, mono):
    fs = _segs(c); im = cv2.imread(fs[min(len(fs)-1, max(0, i))], -1); im = cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC)
    a = cv2.GaussianBlur(cv2.erode(im[..., 3], np.ones((3, 3), np.uint8)), (0, 0), 1.6); f = im[..., :3].astype(np.float32)
    g = (f*np.float32([.14, .5, .36])).sum(2, keepdims=True); f = g+(f-g)*(0 if mono else 1.08); f = np.clip((f-74)*1.35+70, 0, 255)
    if not mono: f = f*np.float32([1.1, 1., .94]); f = np.where(f > 170, 170+75*np.tanh((f-170)/75), f)   # мягкие света
    return f.clip(0, 255).astype(np.uint8), a
def sing(cv, c, i, mid=None, z=1.06, dx=0, dy=0, dark=.42, mono=False):
    """Кадр съёмки: фон притемнён и размыт, между фоном и человеком рисуется mid(cv)."""
    f, a = _sing(c, i, mono); M = np.float32([[z, 0, W/2*(1-z)+dx], [0, z, H/2*(1-z)+dy]])
    f = cv2.warpAffine(f, M, (W, H), borderMode=cv2.BORDER_REPLICATE).astype(np.float32); a = cv2.warpAffine(a, M, (W, H), borderMode=cv2.BORDER_REPLICATE)[..., None].astype(np.float32)/255
    cv[:] = cv2.GaussianBlur(f, (0, 0), 5)*dark
    if mid: mid(cv)
    cv *= 1-a; cv += f*a*1.04

def bloom(cv, k=.10):
    s = cv2.resize(cv, (W//4, H//4), interpolation=cv2.INTER_AREA); s = np.clip(s-185, 0, None)*3
    s = cv2.GaussianBlur(s, (0, 0), 7)+cv2.GaussianBlur(s, (0, 0), 24); return cv+cv2.resize(s, (W, H))*k
