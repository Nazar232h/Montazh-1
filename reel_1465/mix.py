"""Смешанная типографика: гротеск + каллиграфия + узкий жирный, плоские цвета, слова вплотную друг к другу."""
from typo import *
CR, PK, WH, RD = (240, 231, 172), (246, 200, 226), (250, 250, 248), (238, 28, 46)
FONT.update(b=('mont.ttf', 800), l=('mont.ttf', 450), i=('monti.ttf', 750), x=('osw.ttf', 700), g=('great.ttf', None), m=('mark.ttf', None), c=('comfb.ttf', None))
NOKZ = set('gmc')                                 # в этих шрифтах нет ә ғ қ ң ө ұ ү һ
TRK = dict(b=-.055, l=-.05, i=-.05, x=-.015)      # трекинг «вплотную»
BOLD = dict(g=.009, m=.006, c=0)
@functools.lru_cache(200)
def word(s, st, size, col, deco=None, sy=1.):
    """Слой слова (BGRA premult) и точка привязки: центр по ширине, середина строчной высоты."""
    assert not (st in NOKZ and set(s.lower()) & set('әғқңөұүһ')), s
    F = font(st, size); P = int(size*.75); xs = F.getbbox('н'); base = F.getmetrics()[0]; adv = []; x = 0.
    for a, b in zip(s, s[1:]+' '): adv.append(x); x += (F.getlength(a+b)-F.getlength(b) if b != ' ' else F.getlength(a))+TRK.get(st, 0)*size
    im = Image.new('L', (int(x)+2*P, int(size*1.35)+2*P), 0); d = ImageDraw.Draw(im); sw = max(0, int(BOLD.get(st, 0)*size))
    if st in 'gmc': d.text((P, P), s, font=F, fill=255, stroke_width=sw, stroke_fill=255)
    else:
        for ch, ax in zip(s, adv): t = Image.new('L', im.size, 0); ImageDraw.Draw(t).text((P+ax, P), ch, font=F, fill=255); im = Image.fromarray(np.maximum(np.array(im), np.array(t)))
    m = np.array(im).astype(np.float32); ay = P+(xs[1]+xs[3])/2; w = x
    if sy != 1: m = cv2.resize(m, (m.shape[1], int(m.shape[0]*sy)), interpolation=cv2.INTER_CUBIC).clip(0, 255); ay *= sy
    box = None
    if deco == 'box':
        cap = (xs[3]-xs[1])*sy; box = (int(P-.14*size), int(ay-cap*.98), int(P+w+.14*size), int(ay+cap*.92)); b = np.zeros_like(m); cv2.rectangle(b, box[:2], box[2:], 255, -1)
        o = np.dstack([b[..., None]*np.float32(RD[::-1])/255, b]); a = m[..., None]/255; o = o*(1-a)+np.dstack([m[..., None]*np.float32(col[::-1])/255, m])
    else:
        sh = cv2.GaussianBlur(m, (0, 0), max(3, size*.07))*.62; gl = cv2.GaussianBlur(m, (0, 0), size*.16)*.08; a = m[..., None]/255; c = np.float32(col[::-1])/255
        o = np.dstack([gl[..., None]*c, np.maximum(sh, gl)])*(1-a)+np.dstack([m[..., None]*c, m])
    return o.clip(0, 255).astype(np.uint8), (P+w/2, ay), w
@functools.lru_cache(20)
def _ring(w, h, seed=1):
    r = np.random.default_rng(seed); a = np.linspace(-2.5, 2*np.pi-1.9, 160); k = 1+.035*np.sin(a*2+r.uniform(0, 6))+.05*(a-a[0])/6.3
    return np.stack([np.cos(a)*w/2*k, np.sin(a)*h/2*k], 1)
def ring(cv, t, t0, x, y, w, h, col=RD, th=9, dur=.3):
    """Обводка «от руки», рисуется по кругу."""
    if t < t0: return
    q = _ring(w, h); n = max(2, int(len(q)*min(1, ease((t-t0)/dur)*1.02))); p = ((q[:n]+(x, y))*16).astype(np.int32); m = np.zeros((H, W), np.uint8)
    cv2.polylines(m, [p], False, 255, th, cv2.LINE_AA, 4); a = m[..., None].astype(np.float32)/255; cv *= 1-a; cv += a*np.float32(col[::-1])
def mix(cv, t, items, push=.03, a=1.):
    """items: (слово, t, стиль, кегль, x, y, цвет[, deco[, sy]]). Слова всплывают мягко, каллиграфия пишется слева направо."""
    T0 = min(q[1] for q in items); z = 1+push*(t-T0)
    for q in items:
        s, t0, st, size, x, y, col = q[:7]; deco = q[7] if len(q) > 7 else None; sy = q[8] if len(q) > 8 else 1.; u = t-t0
        if u < -1e-6: continue
        L, (ax, ay), w = word(s, st, size, col, deco, sy); e = ease(u/.24); al = min(1, .3+u/.1); dy = (1-e)*size*.32; k = z*(1+.10*(1-e)); c = L
        if st in 'gmc' or deco == 'box':
            d = .26 if st in 'gmc' else .14; f = L.shape[1]*min(1, u/d+.12)*1.15; c = (L*np.clip((f-np.arange(L.shape[1]))/(.10*L.shape[1]), 0, 1)[None, :, None]).astype(np.uint8); al = 1; dy *= .3
        elif u < .07: c = cv2.blur(L, (1, int(size*.3*(1-u/.09)) | 1))
        X, Y = W/2+(x-W/2)*z, H/2+(y-H/2)*z+dy; put(cv, c, X+(c.shape[1]/2-ax)*k, Y+(c.shape[0]/2-ay)*k, k, 0, al*a)
def arc(cv, t, s, t0, st, size, x, y, R, col, a=1.):
    """Слово по дуге, буквы вступают волной."""
    F = font(st, size); ws = [F.getlength(c)+TRK.get(st, 0)*size for c in s]; tot = sum(ws); p = -tot/2
    for i, (c, w) in enumerate(zip(s, ws)):
        u = t-t0-i*.02; g = (p+w/2)/R; p += w
        if u < 0 or c == ' ': continue
        L, (ax, ay), _ = word(c, st, size, col); e = ease(u/.2); r = R+(1-e)*size*.5; put(cv, L, x+math.sin(g)*r, y+R-math.cos(g)*r, 1, math.degrees(g), min(1, .3+u/.1)*a)
@functools.lru_cache(30)
def _big(s, st, sp):
    F = font(st, 420); b = F.getbbox(s); im = Image.new('L', (int(sum(F.getlength(c)+sp*420 for c in s))+40, b[3]-b[1]+40), 0); d = ImageDraw.Draw(im); x = 20
    for c in s: d.text((x, 20-b[1]), c, font=F, fill=255); x += F.getlength(c)+sp*420
    return np.array(im)
def big(cv, t, t0, s, y, h, col=RD, a=1., w=1400, st='x', sp=.03, push=.05):
    """Огромное плоское слово ЗА человеком."""
    if t < t0: return
    m = _big(s, st, sp); e = ease((t-t0)/.22); z = 1+push*(t-t0)+.2*(1-e); sx, sy = w/m.shape[1]*z, h/m.shape[0]*z
    g = cv2.warpAffine(m, np.float32([[sx, 0, W/2-w*z/2], [0, sy, y-h*z/2]]), (W, H), flags=cv2.INTER_AREA).astype(np.float32)[..., None]/255*a*e
    q = math.exp(-max(0, t-t0-.05)/.1); cv *= 1-g; cv += g*(np.float32(col[::-1])*(1-q)+255*q)
