"""Набор примитивов: текст, камера, рисованные «скримбл»-наклейки."""
import math, random, functools, os
import skia

W, H = 1440, 1080
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.environ.get('SRC', os.path.join(HERE, 'src'))

INK, PAPER, RED, YEL = 0xFF17120F, 0xFFF6F1EC, 0xFFE8280C, 0xFFFFD21A
PINK, CYAN, LIME, GREEN, BLUE, VIOLET, ORANGE = 0xFFFF1F8F, 0xFF19E3FF, 0xFFB6F21A, 0xFF12A366, 0xFF2A3BFF, 0xFF9B4DFF, 0xFFFF6A13
WHITE, BLACK, COFFEE = 0xFFFFFFFF, 0xFF000000, 0xFF4A2413

clamp = lambda x, a=0., b=1.: a if x < a else b if x > b else x
def pr(t, a, d): return clamp((t - a) / d)
def out(x, n=3): return 1 - (1 - x) ** n
def expo(x): return 1 if x >= 1 else 1 - 2 ** (-10 * x)
def io(x): return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2
def back(x, s=1.9): return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2
def mix(a, b, p): return a + (b - a) * p
def mixc(a, b, p):
    r = 0
    for s in (24, 16, 8, 0): r |= int(mix(a >> s & 255, b >> s & 255, p)) << s
    return r

@functools.lru_cache(None)
def face(n): return skia.Typeface.MakeFromFile(f'{HERE}/fonts/{n}.ttf')
@functools.lru_cache(512)
def font(n, s):
    f = skia.Font(face(n), s); f.setSubpixel(True); f.setEdging(skia.Font.Edging.kAntiAlias)
    f.setHinting(skia.FontHinting.kNone); return f
def P(c, a=1., **k):
    p = skia.Paint(AntiAlias=True, Color=c, **k); p.setAlphaf(((c >> 24) / 255) * clamp(a)); return p
def tw(s, n, size, tr=0): 
    f = font(n, size); return sum(f.measureText(ch) + tr * size for ch in s) - (tr * size if s else 0)
TR = {'mont800': -.035, 'mont900': -.04, 'mont700': -.03}

def text(c, s, x, y, n, size, col=INK, a=1., al='c', blur=0, tr=None, paint=None):
    if a <= 0 or not s: return
    tr = TR.get(n, -.015) if tr is None else tr
    if n.startswith('cav'): tr = 0
    f = font(n, size); w = tw(s, n, size, tr)
    if al == 'c': x -= w / 2
    elif al == 'r': x -= w
    p = paint or P(col, a)
    if blur > .3: p.setImageFilter(skia.ImageFilters.Blur(blur, blur))
    b = skia.TextBlobBuilder(); g = f.textToGlyphs(s); xs = []; cx = 0
    for ch in s: xs.append(cx); cx += f.measureText(ch) + tr * size
    b.allocRunPosH(f, g, xs, 0)
    c.drawTextBlob(b.make(), x, y, p)
    return x, w

def words(c, items, x, y, n, size, t, col=INK, al='c', gap=.27, d=.34, dy=.35, blur=16, a=1.):
    """items: [(слово, время)] или [(слово, время, цвет, шрифт)] — слово выплывает из блюра."""
    ws = [tw(i[0], i[3] if len(i) > 3 else n, size, TR.get(i[3] if len(i) > 3 else n, -.015)) for i in items]
    tot = sum(ws) + gap * size * (len(ws) - 1)
    if al == 'c': x -= tot / 2
    for i, w in zip(items, ws):
        p = pr(t, i[1] - .06, d); e = out(p)
        if p > 0: text(c, i[0], x, y + (1 - e) * dy * size, i[3] if len(i) > 3 else n, size, i[2] if len(i) > 2 and i[2] else col, e * a, 'l', (1 - e) * blur)
        x += w + gap * size

def typed(s, p): return s[:int(round(len(s) * clamp(p)))]

@functools.lru_cache(24)
def _img(path): return skia.Image.open(path)
def frame(d, t):
    i = max(1, int(t * 30 + 1e-4) + 1); return _img(f'{SRC}/{d}/{i:04d}.jpg')
SAMP = skia.SamplingOptions(skia.CubicResampler.Mitchell())
def cut(c, d, f, x, y, s, a=1., outline=0, ocol=WHITE, ox=0, oy=0):
    im = _img(f'{SRC}/cut/{d}{int(f):04d}.png'); p = P(BLACK, a)
    if outline:
        q = P(BLACK, a); fl = skia.ImageFilters.Dilate(outline, outline)
        q.setImageFilter(skia.ImageFilters.ColorFilter(skia.ColorFilters.Blend(ocol, skia.BlendMode.kSrcIn), fl))
        c.save(); c.translate(x + ox, y + oy); c.scale(s, s); c.drawImage(im, 0, 0, SAMP, q); c.restore()
    c.save(); c.translate(x, y); c.scale(s, s); c.drawImage(im, 0, 0, SAMP, p); c.restore()

def cover(c, im, r, fx=.5, fy=.5, z=1., paint=None):
    """вписать кадр в прямоугольник r с заполнением; fx, fy — точка фокуса кадра"""
    x, y, w, h = r; k = max(w / im.width(), h / im.height()) * z
    sw, sh = w / k, h / k
    sx = clamp(fx * im.width() - sw / 2, 0, im.width() - sw); sy = clamp(fy * im.height() - sh / 2, 0, im.height() - sh)
    c.drawImageRect(im, skia.Rect.MakeXYWH(sx, sy, sw, sh), skia.Rect.MakeXYWH(x, y, w, h), SAMP, paint or P(BLACK))

def shadow(c, r, rad, a=.3, bl=34, dy=22):
    p = P(BLACK, a); p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, bl))
    c.drawRoundRect(skia.Rect.MakeXYWH(r[0], r[1] + dy, r[2], r[3]), rad, rad, p)
def card(c, im, r, rad=36, fx=.5, fy=.5, z=1., sh=.3):
    if sh: shadow(c, r, rad, sh)
    c.save(); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(*r), rad, rad), True); cover(c, im, r, fx, fy, z); c.restore()
def pill(c, s, x, y, size, bg, fg, p=1., n='onest600', a=1., padx=.62, h=1.72, rad=None, dot=None):
    """пилюля, растягивается из точки; (x,y) — центр"""
    if p <= 0: return
    e = back(p, 1.3); w = tw(s, n, size, -.015) + 2 * padx * size + (size * .75 if dot else 0); hh = h * size
    ww = max(hh * .4, w * e)
    c.drawRoundRect(skia.Rect.MakeXYWH(x - ww / 2, y - hh / 2, ww, hh), rad or hh / 2, rad or hh / 2, P(bg, a))
    q = pr(p, .45, .5)
    if dot: c.drawCircle(x - w / 2 + padx * size + size * .22, y, size * .22, P(dot, q * a))
    text(c, s, x + (size * .37 if dot else 0), y + size * .35, n, size, fg, q * a, 'c', (1 - q) * 8)
    return w

def glow(c, x, y, r, col, a=1., mode=None):
    p = P(WHITE, a); p.setShader(skia.GradientShader.MakeRadial((x, y), r, [col, col & 0xFFFFFF], [0, 1]))
    if mode: p.setBlendMode(mode)
    c.drawCircle(x, y, r, p)
def linear(c, x0, y0, x1, y1, cols, pos=None, rect=(0, 0, W, H)):
    p = P(WHITE); p.setShader(skia.GradientShader.MakeLinear([(x0, y0), (x1, y1)], cols, pos)); c.drawRect(skia.Rect.MakeXYWH(*rect), p)

def cursor(c, x, y, s=1., press=0., tilt=0.):
    c.save(); c.translate(x, y); c.rotate(tilt); c.scale(s * (1 - .15 * press), s * (1 - .15 * press))
    pts = [(0, 0), (0, 92), (24, 70), (42, 108), (62, 98), (44, 62), (76, 60)]
    pa = skia.Path(); pa.addPoly([skia.Point(*q) for q in pts], True)
    sh = P(BLACK, .32); sh.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 9))
    c.save(); c.translate(26 - 14 * press, 30 - 16 * press); c.drawPath(pa, sh); c.restore()
    st = P(0xFF9E1A06, Style=skia.Paint.kStrokeAndFill_Style, StrokeWidth=11, StrokeJoin=skia.Paint.kRound_Join)
    c.save(); c.translate(6, 6); c.drawPath(pa, st); c.restore()
    p = P(WHITE, Style=skia.Paint.kStrokeAndFill_Style, StrokeWidth=9, StrokeJoin=skia.Paint.kRound_Join)
    p.setShader(skia.GradientShader.MakeLinear([(0, 0), (50, 100)], [0xFFFFC04A, 0xFFF07A12])); c.drawPath(pa, p); c.restore()

# ---------- рисованные наклейки ----------
PALS = [(PINK, YEL, CYAN), (VIOLET, CYAN, YEL), (RED, YEL, PINK), (BLUE, CYAN, PINK), (ORANGE, YEL, VIOLET), (0xFFFFFFFF, 0xFF111111, PINK)]
def tick(t, fps=8): return int(t * fps + 1e-6)
def jit(pts, seed, amt):
    r = random.Random(seed); return [(x + r.uniform(-amt, amt), y + r.uniform(-amt, amt)) for x, y in pts]
def smooth(pts, closed=True):
    p = skia.Path(); n = len(pts); p.moveTo(*pts[0])
    for i in range(n if closed else n - 1):
        g = lambda k: pts[k % n] if closed else pts[int(clamp(k, 0, n - 1))]
        a, b, d, e = g(i - 1), g(i), g(i + 1), g(i + 2)
        p.cubicTo(b[0] + (d[0] - a[0]) / 6, b[1] + (d[1] - a[1]) / 6, d[0] - (e[0] - b[0]) / 6, d[1] - (e[1] - b[1]) / 6, d[0], d[1])
    if closed: p.close()
    return p
def blob(c, pts, col, t, amt=3, seed=0, out_=None, ow=7, a=1., curve=True):
    q = jit(pts, seed * 977 + tick(t), amt)
    if curve: pa = smooth(q)
    else: pa = skia.Path(); pa.addPoly([skia.Point(*z) for z in q], True)
    if col is not None: c.drawPath(pa, P(col, a))
    if out_ is not None: c.drawPath(pa, P(out_, a, Style=skia.Paint.kStroke_Style, StrokeWidth=ow, StrokeJoin=skia.Paint.kRound_Join))
    return pa
def stroke(c, pts, col, t, w=7, amt=3, seed=0, a=1., p=1., curve=True):
    q = jit(pts, seed * 991 + tick(t), amt); pa = smooth(q, False)
    if p < 1:
        m = skia.PathMeasure(pa, False); d = skia.Path(); m.getSegment(0, m.getLength() * clamp(p), d, True); pa = d
    c.drawPath(pa, P(col, a, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join))
def ring(cx, cy, rx, ry, n=14, rot=0): return [(cx + rx * math.cos(rot + i * 2 * math.pi / n), cy + ry * math.sin(rot + i * 2 * math.pi / n)) for i in range(n)]
def flower(c, x, y, r, t, seed=0, pal=None, s=1.):
    if s <= 0: return
    r *= s; k = tick(t, 4) + seed; pal = pal or PALS[k % len(PALS)]; kind = (k // 2 + seed) % 3; rot = seed + .12 * math.sin(tick(t) * 1.7)
    if kind < 2:
        for i in range(6):
            an = rot + i * math.pi / 3; blob(c, ring(x + math.cos(an) * r * .6, y + math.sin(an) * r * .6, r * .42, r * .42, 8), pal[0], t, r * .04, seed + i)
        blob(c, ring(x, y, r * .5, r * .5, 8), pal[0], t, 1, seed); blob(c, ring(x, y, r * .33, r * .33, 8), pal[1], t, r * .03, seed + 9); blob(c, ring(x, y, r * .15, r * .15, 7), pal[2], t, 1, seed + 7)
    else: heart(c, x, y, r, pal[0], t, seed); heart(c, x, y, r * .5, pal[1], t, seed)
def heart(c, x, y, r, col, t, seed=0):
    pts = []
    for i in range(20):
        a = i * 2 * math.pi / 20; pts.append((x + r * .06 * 16 * math.sin(a) ** 3, y - r * .06 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))))
    blob(c, pts, col, t, r * .03, seed)
def star(c, x, y, r, col, t, seed=0, rot=0, k=.3):
    pts = [(x + (r if i % 2 == 0 else r * k) * math.cos(rot + i * math.pi / 4), y + (r if i % 2 == 0 else r * k) * math.sin(rot + i * math.pi / 4)) for i in range(8)]
    blob(c, pts, col, t, r * .05, seed, curve=False)
def steam(c, x, y, h, t, col=WHITE, n=3, gap=34, w=9, a=1.):
    for i in range(n):
        xx = x + (i - (n - 1) / 2) * gap; ph = t * 5 + i * 1.3
        stroke(c, [(xx + math.sin(ph + j * .9) * 13, y - j * h / 6) for j in range(7)], col, t, w, 2, i, a)
def comet(c, x, y, r, t, ang=-32):
    """своя комета-наклейка: слои плоского цвета, хвост летит назад-вверх"""
    c.save(); c.translate(x, y); c.rotate(ang)
    def body(k, L, col, seed):
        top, bot = [], []
        for i in range(1, 8):
            u = i / 7; wob = math.sin(tick(t, 12) * 1.9 + i * 1.4 + seed) * r * .1 * u
            hw = r * k * (1 - u) ** .62 + (r * .02)
            top.append((u * L, -hw + wob)); bot.append((u * L, hw + wob))
        hd = [(math.cos(a) * r * k, math.sin(a) * r * k) for a in [math.pi * (.5 + j / 6) for j in range(7)]]
        blob(c, hd + top + bot[::-1], col, t, r * .03, seed)
    body(1.18, r * 6.2, PINK, 1); body(1., r * 5.4, RED, 2); body(.78, r * 4, ORANGE, 3); body(.56, r * 2.6, YEL, 4)
    blob(c, ring(0, 0, r * .34, r * .34, 10), WHITE, t, r * .03, 5)
    for i in range(6):
        u = ((t * 1.6 + i / 6) % 1); star(c, r * (1.5 + 5.5 * u), math.sin(i * 2.4) * r * (1.25 - .4 * u), r * .22 * (1 - u), [YEL, CYAN, PINK][i % 3], t, i, i)
    c.restore()
def cup(c, x, y, s, t, liquid=COFFEE, body=WHITE, pat=None, seed=0):
    """пиала/чашка"""
    c.save(); c.translate(x, y); c.scale(s, s)
    blob(c, ring(0, 96, 118, 20), 0xFF111111, t, 2, seed, a=.18)
    blob(c, [(-100, -40), (-92, 10), (-62, 62), (-34, 84), (34, 84), (62, 62), (92, 10), (100, -40), (50, -30), (0, -26), (-50, -30)], body, t, 2.5, seed)
    blob(c, ring(0, -40, 101, 25, 16), 0xFFE9DFD6, t, 1.5, seed + 1); blob(c, ring(0, -36, 86, 17, 16), liquid, t, 1.5, seed + 2)
    for i, dx in enumerate((-52, 0, 52)): flower(c, dx, 22 + (8 if dx == 0 else 0), 24, t, seed + i, pat)
    c.restore()
def grain(c, i, a=.05):
    p = P(WHITE, a); p.setShader(skia.PerlinNoiseShader.MakeFractalNoise(.8, .8, 2, float(i % 7))); p.setBlendMode(skia.BlendMode.kOverlay)
    p.setColorFilter(skia.ColorFilters.Matrix([.33, .33, .33, 0, 0] * 3 + [0, 0, 0, 0, 1])); c.drawPaint(p)
