"""Kinetic lyrics over a lip-sync clip.
usage: render.py lip.mp4 mask.npy out.mp4 [--stills t1,t2,... sheet.jpg]"""
import cv2, numpy as np, math, os, subprocess, sys
from functools import lru_cache
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont
cv2.setNumThreads(1)
W, H, FPS = 1080, 1920, 30
HERE = os.path.dirname(os.path.abspath(__file__))
WHITE, LIME, PINK = (255, 250, 240), (226, 255, 46), (255, 62, 142)
FONTS = {'big': ('Dela.ttf', None), 'glam': ('Playfair-Italic.ttf', 900), 'hand': ('Caveat.ttf', 700)}
CUTS = [0, 1.767, 3.9, 6.933, 8.167, 11.367, 14.367, 99]
FACE = [(400, 900), (470, 900), (560, 850), (560, 1080), (520, 840), (460, 950), (520, 850)]
# (time, zoom strength): word accents landing on the beat
HITS = [(.45, .05), (1.2, .04), (1.767, .05), (2.98, .09), (3.9, .04), (4.16, .05), (5.29, .05), (6.12, .08),
        (6.933, .04), (7.2, .09), (8.3, .04), (8.63, .05), (9.5, .08), (10.45, .03), (10.66, .04), (10.92, .05),
        (11.2, .06), (11.7, .07), (12.67, .04), (13.7, .08), (14.26, .06), (14.85, .10), (15.6, .08), (16.05, .12)]

def clamp(x): return max(0., min(1., x))
def out_back(x, s=2.2): x = clamp(x) - 1; return 1 + (s + 1) * x**3 + s * x * x
def out_cubic(x): return 1 - (1 - clamp(x))**3

@lru_cache(None)
def font(name, size):
    f, w = FONTS[name]; F = ImageFont.truetype(f'{HERE}/fonts/{f}', size)
    if w: F.set_variation_by_axes([w])
    return F

PAD = 44
@lru_cache(None)
def glyph(ch, name, size, color, sy, outline):
    """premultiplied RGBA sprite of one glyph with baked shadow; origin = left/baseline"""
    F = font(name, size); a, d = F.getmetrics(); w = int(F.getlength(ch)) + 2 * PAD + size // 3
    im = Image.new('L', (w, a + d + 2 * PAD)); dr = ImageDraw.Draw(im); o = (PAD + size // 6, PAD)
    if outline:
        dr.text(o, ch, font=F, fill=0, stroke_width=4, stroke_fill=255); dr.text(o, ch, font=F, fill=0)
    else: dr.text(o, ch, font=F, fill=255)
    m = np.asarray(im, np.float32) / 255
    if sy != 1: m = cv2.resize(m, None, fx=1, fy=sy, interpolation=cv2.INTER_CUBIC).clip(0, 1)
    sh = cv2.GaussianBlur(np.roll(m, (7, 5), (0, 1)), (0, 0), 10) * (0 if outline else .75)
    al = m + sh * (1 - m)
    return np.dstack([m[..., None] * np.array(color, np.float32), al]), (PAD + size // 6, (PAD + a) * sy)

def layout(text, name, size, track):
    F = font(name, size)
    xs = [F.getlength(text[:i]) + track * i for i in range(len(text))]
    return xs, F.getlength(text) + track * (len(text) - 1)

def draw(img, spr, org, x, y, s, rot, alpha, sx=1.):
    """composite sprite with its centre-of-glyph scaling around (x,y)"""
    if alpha <= .01 or s <= .01: return
    h, w = spr.shape[:2]; c, n = math.cos(rot), math.sin(rot)
    A = np.array([[c * s * sx, -n * s, 0], [n * s * sx, c * s, 0]], np.float32)
    A[:, 2] = np.array([x, y]) - A[:, :2] @ np.array(org)
    P = (A[:, :2] @ np.array([[0, w, 0, w], [0, 0, h, h]])).T + A[:, 2]
    x0, y0 = np.maximum(np.floor(P.min(0)), 0).astype(int); x1, y1 = np.minimum(np.ceil(P.max(0)), (W, H)).astype(int)
    if x1 <= x0 or y1 <= y0: return
    A[:, 2] -= (x0, y0)
    q = cv2.warpAffine(spr, A, (int(x1 - x0), int(y1 - y0)), flags=cv2.INTER_LINEAR)
    r = img[y0:y1, x0:x1]; r *= 1 - q[..., 3:] * alpha; r += q[..., :3] * alpha

class T:
    """text block: `at` is one start time or a list of (letter index, time) for syllables"""
    def __init__(s, text, at, end, cx, y, font='big', size=None, width=None, color=WHITE, sy=1., track=0, rot=0,
                 anim='slam', front=False, ghost=None, outline=False, stag=.022, alpha=1., wobble=0):
        if size is None: size = int(200 * width / layout(text, font, 200, track)[1])
        s.__dict__.update(text=text, end=end, cx=cx, y=y, font=font, size=size, color=color, sy=sy, track=track,
                          rot=math.radians(rot), anim=anim, front=front, ghost=ghost, outline=outline, alpha=alpha, wobble=wobble)
        s.xs, s.w = layout(text, font, size, track)
        syl = at if isinstance(at, list) else [(0, at)]
        s.t0 = []
        for i in range(len(text)):
            k, st = [p for p in syl if p[0] <= i][-1]; s.t0.append(st + (i - k) * stag)
    def draw(s, img, t):
        if t >= s.end - .001 or t < (s.ghost if s.ghost is not None else s.t0[0] - .001): return
        fo = clamp((s.end - t) / .06); c, n = math.cos(s.rot), math.sin(s.rot)
        for i, ch in enumerate(s.text):
            if ch == ' ': continue
            adv = font(s.font, s.size).getlength(ch); hh = s.size * .36 * s.sy
            def put(spr, org, dx, dy, sc, r, al, sx=1.):
                lx = s.xs[i] - s.w / 2 + adv / 2 + dx; ly = dy - hh
                draw(img, spr, (org[0] + adv / 2, org[1] - hh), s.cx + lx * c - ly * n, s.y + lx * n + ly * c,
                     sc, s.rot + r, al * fo * s.alpha, sx)
            if s.ghost is not None and t < s.t0[i] + .06:
                put(*glyph(ch, s.font, s.size, WHITE, s.sy, True), 0, 0, 1, 0, .55 * clamp((t - s.ghost) / .1 + .5))
            p = t - s.t0[i]
            if p < 0: continue
            dx = dy = r = 0; sc = 1; al = 1; sx = 1.
            if s.anim == 'slam': sc = 1 + .9 * (1 - out_cubic(p / .16)) - .06 * math.sin(clamp((p - .13) / .16) * math.pi); al = clamp(p / .05 + .35)
            elif s.anim == 'pop': sc = .25 + .75 * out_back(p / .24); al = clamp(p / .05 + .3); r = .25 * (1 - out_cubic(p / .24)) * (1 if i % 2 else -1)
            elif s.anim == 'rise': k = 1 - out_back(p / .32, 1.4); dy = 130 * k; al = clamp(p / .12 + .2); r = .18 * k
            elif s.anim == 'flip': sx = max(.03, abs(math.cos((1 - out_cubic(p / .34)) * math.pi * 1.5))); al = clamp(p / .06 + .3)
            elif s.anim == 'drop': dy = -220 * (1 - out_cubic(p / .2)); al = clamp(p / .06 + .2); r = [.10, -.07, .13, -.12, .06, -.10, .16][i % 7] * out_cubic((p - .15) / .4); dy += [0, 14, 30, 10, 36, 16, 44][i % 7] * out_cubic((p - .15) / .4)
            elif s.anim == 'write': al = clamp(p / .07); dx = -14 * (1 - out_cubic(p / .15))
            if s.wobble: dy += s.wobble * math.sin(t * 7 + i * .9); r += s.wobble * .003 * math.sin(t * 9 + i * 1.7)
            put(*glyph(ch, s.font, s.size, s.color, s.sy, s.outline), dx, dy, sc, r, al, sx)

def wall(word, at, end, color, size, step, alpha):
    """rows of the same word filling the background behind the person"""
    L = []
    for k, y in enumerate(range(640, 1960, step)):
        L.append(T('  '.join([word] * 3), at + k * .035, end, W / 2 + (-90 if k % 2 else 90), y, size=size, color=color, outline=bool(k % 2), anim='write', stag=.002, alpha=alpha))
    return L

ITEMS = [
    T('ДИНАСТИЯ', [(0, .45), (2, .75), (5, 1.15), (7, 1.42)], 1.767, 540, 455, width=960, sy=2.0, color=LIME, ghost=0),
    T('вчера был', [(0, 2.15), (6, 2.72)], 3.9, 380, 225, 'hand', 150, rot=-5, anim='write', stag=.05),
    T('Гламур', 2.96, 3.9, 540, 540, 'glam', width=960, color=PINK, anim='flip', stag=.04, sy=1.15, wobble=5),
    T('утром', 3.9, 4.76, 330, 200, 'hand', 150, rot=-5, anim='write', stag=.04),
    T('ПРОСПАЛ', 4.16, 4.76, 540, 405, width=930, sy=1.45, anim='drop', stag=.03),
    T('на', 4.68, 6.08, 230, 185, 'hand', 140, rot=-6, anim='write', stag=.04),
    T('маникюр', [(0, 4.84), (2, 5.05), (4, 5.29)], 6.08, 540, 350, 'glam', width=960, color=PINK, anim='rise', stag=.04, wobble=4),
    T('БЛИН!', 6.1, 6.76, 540, 400, width=880, sy=1.4, color=LIME, anim='slam', stag=.012, rot=-3),
    T('боже', 6.76, 8.167, 540, 330, 'hand', 230, rot=-4, anim='write', stag=.05),
    T('ГОСПОДИ', [(0, 7.1), (3, 7.36), (5, 7.6)], 8.167, 540, 760, width=1000, sy=2.7, color=LIME, anim='rise', stag=.03),
    T('помоги', 8.22, 9.04, 540, 1320, 'hand', 170, rot=-4, anim='write', stag=.04, front=True),
    T('ПОНЯТЬ', 8.62, 9.04, 540, 1530, width=800, sy=1.25, anim='slam', front=True, stag=.015),
    T('в чём мне', [(0, 9.05), (6, 9.28)], 10.4, 500, 1315, 'hand', 165, rot=-4, anim='write', stag=.04, front=True),
    T('ПОЙТИ?', [(0, 9.5), (3, 9.75)], 10.4, 540, 1530, width=800, sy=1.3, color=LIME, anim='pop', stag=.03, front=True),
    T('О', 10.45, 11.17, 200, 1500, size=230, sy=1.2, color=WHITE, anim='pop', front=True, wobble=8),
    T('О', 10.66, 11.17, 480, 1500, size=270, sy=1.2, color=PINK, anim='pop', front=True, wobble=8),
    T('О', 10.92, 11.17, 790, 1500, size=310, sy=1.2, color=LIME, anim='pop', front=True, wobble=8),
    *wall('ПРОБЛЕМ', 11.7, 12.62, WHITE, 92, 118, .5),
    T('МИЛЛИОН', [(0, 11.18), (3, 11.367), (5, 11.52)], 12.62, 540, 330, width=960, sy=1.5, color=LIME, anim='slam', stag=.02),
    T('ПРОБЛЕМ', 11.7, 12.62, 540, 545, width=960, sy=1.35, anim='slam', stag=.02),
    T('но неважно', [(0, 12.64), (3, 12.8)], 13.24, 540, 440, 'hand', 230, rot=-5, anim='write', stag=.035),
    T('нету', 13.24, 14.8, 270, 195, 'hand', 170, rot=-5, anim='write', stag=.04),
    T('ОСТРЫХ', 13.68, 14.367, 540, 440, width=960, sy=1.4, color=PINK, anim='slam', stag=.03),
    T('ТЕМ', 14.24, 14.367, 540, 640, width=560, sy=1.0, anim='slam', stag=.01),
    T('ОСТРЫХ ТЕМ', 14.366, 14.8, 540, 360, width=960, sy=1.4, color=PINK, anim='hold', stag=0),  # one line after the cut
    *wall('ВАУ', 16.05, 99, PINK, 210, 230, .8),
    T('ВАУ', 14.82, 99, 540, 440, width=880, sy=1.05, color=LIME, anim='slam', stag=.03, wobble=3),
    T('ну ВАУ', [(0, 15.46), (3, 15.6)], 15.98, 540, 1480, width=820, sy=1.3, anim='pop', stag=.03, front=True),
    T('это', 15.98, 99, 250, 1300, 'hand', 190, color=LIME, rot=-6, anim='write', stag=.03, front=True),
    T('ВАУ!', 16.05, 99, 540, 1500, width=860, sy=1.0, color=WHITE, anim='slam', stag=.02, front=True, wobble=3),
]
STICKER = [(2.96, 3.9), (7.1, 8.167), (11.7, 12.62), (14.82, 99)]  # white cut-out outline
VIG = None

def star(img, x, y, r, rot, col):
    P = [(x + (r if k % 2 == 0 else r * .16) * math.cos(rot + k * math.pi / 4), y + (r if k % 2 == 0 else r * .16) * math.sin(rot + k * math.pi / 4)) for k in range(8)]
    x0, y0 = max(int(x - r - 2), 0), max(int(y - r - 2), 0); R = img[y0:int(y + r + 3), x0:int(x + r + 3)]
    if R.size == 0: return
    m = np.zeros(R.shape[:2], np.uint8); cv2.fillPoly(m, [np.int32((np.array(P) - (x0, y0)) * 16)], 255, cv2.LINE_AA, 4)
    m = m[..., None].astype(np.float32) / 255; R *= 1 - m; R += m * np.array(col, np.float32)

def sparkles(img, t, a, b, seed):
    if not a <= t < b: return
    g = np.random.default_rng(seed)
    for _ in range(16):
        x, y, s, d = g.uniform(50, 1030), g.uniform(180, 780), g.uniform(20, 58), g.uniform(0, .6)
        q = ((t - a - d) % .6) / .6
        if t - a > d: star(img, x, y, s * math.sin(q * math.pi) + .1, q * .8, WHITE)

def frame(src, mask, t):
    global VIG
    k = max(i for i, c in enumerate(CUTS[:-1]) if t >= c - .001); fx, fy = FACE[k]
    z = 1.02 + .018 * (t - CUTS[k]) + sum(a * math.exp(-(t - h) / .11) for h, a in HITS if t >= h - .001 and t - h < .8)
    kick = sum(a * math.exp(-(t - h) / .06) for h, a in HITS if t >= h - .001 and t - h < .4)
    A = np.array([[z, 0, fx * (1 - z)], [0, z, fy * (1 - z)]], np.float32)
    def up(im, s): B = A.copy(); B[:, :2] *= s; return cv2.warpAffine(im, B, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    f = up(src, 1.5); f = cv2.addWeighted(f, 1.35, cv2.GaussianBlur(f, (0, 0), 1.6), -.35, 0).astype(np.float32)
    m = up(mask, 3.).astype(np.float32) / 255; m = np.clip((m - .3) / .45, 0, 1); m = m * m * (3 - 2 * m)
    f = 255 * np.clip(f / 255, 0, 1)**.93; g = f.mean(2, keepdims=True); f = g + (f - g) * 1.08; f = np.clip((f - 118) * 1.07 + 120, 0, 255)
    bg = f * .66; plain = bg.copy()
    for i in ITEMS:
        if not i.front: i.draw(bg, t)
    sparkles(bg, t, 2.98, 3.9, 3); sparkles(bg, t, 5.0, 6.08, 8); sparkles(bg, t, 14.85, 99, 5)
    # the shirt mask gets unreliable near the bottom edge: fade background graphics out there
    low = np.clip((np.arange(H, dtype=np.float32)[:, None, None] - 1300) / 250, 0, 1); bg = bg * (1 - low) + plain * low
    if any(a <= t < b for a, b in STICKER):
        s = cv2.resize(m, (W // 2, H // 2)); s = cv2.dilate(s, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
        s = cv2.resize(cv2.GaussianBlur(s, (0, 0), 1.2), (W, H))[..., None]; s = np.clip((s - .3) * 2.5, 0, 1) * (1 - low)
        bg = bg * (1 - s) + np.array(WHITE, np.float32) * s
    o = bg * (1 - m[..., None]) + f * m[..., None]
    if VIG is None:
        yy = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]; VIG = 1 - .45 * np.clip((yy - .6) / .25, 0, 1)
    v = max([min(clamp((t - i.t0[0] + .12) / .12), clamp((i.end + .12 - t) / .12)) for i in ITEMS if i.front]); o = o * (1 - v * (1 - VIG))
    for i in ITEMS:
        if i.front: i.draw(o, t)
    d = int(round(kick * 110))
    if d: o = np.dstack([np.roll(o[..., 0], d, 1), o[..., 1], np.roll(o[..., 2], -d, 1)])
    for c in CUTS[1:-1]:
        if 0 <= t - c + .001 < .1: o = o + (255 - o) * .28 * (1 - (t - c) / .1)
    return np.clip(o, 0, 255).astype(np.uint8)

def chunk(a):
    src, mp, i0, i1, out, pick = a
    M = np.load(mp, mmap_mode='r'); c = cv2.VideoCapture(src)
    p = None if pick else subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-',
        '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-threads', '1', '-preset', 'fast', '-crf', '17', '-bf', '0',
        '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', out], stdin=subprocess.PIPE)
    R = []
    for i in range(i1):
        if not c.grab(): break
        if i < i0 or (pick and i not in pick): continue
        r = frame(cv2.cvtColor(c.retrieve()[1], cv2.COLOR_BGR2RGB), np.asarray(M[i]), i / FPS)
        if pick: R.append((i, cv2.resize(r, (360, 640), interpolation=cv2.INTER_AREA)))
        else: p.stdin.write(r.tobytes())
    if p: p.stdin.close(); assert p.wait() == 0
    return R

if __name__ == '__main__':
    src, mp, out = sys.argv[1:4]; N = len(np.load(mp, mmap_mode='r')); n = 4
    pick = [int(round(float(x) * FPS)) for x in sys.argv[5].split(',')] if '--stills' in sys.argv else None
    if pick: jobs = [(src, mp, 0, N, '', pick[j::n]) for j in range(n) if pick[j::n]]
    else: jobs = [(src, mp, N * j // n, N * (j + 1) // n, f'{out}.{j}.mp4', None) for j in range(n)]
    with Pool(n) as P: R = P.map(chunk, jobs, 1)
    if pick:
        I = [x[1] for x in sorted(sum(R, []), key=lambda x: x[0])]; I += [np.zeros_like(I[0])] * (-len(I) % 7)
        cv2.imwrite(sys.argv[6], cv2.cvtColor(np.vstack([np.hstack(I[k:k + 7]) for k in range(0, len(I), 7)]), cv2.COLOR_RGB2BGR))
    else:
        open(out + '.txt', 'w').write(''.join(f"file '{os.path.abspath(j[4])}'\n" for j in jobs))
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', out + '.txt', '-i', src, '-map', '0:v', '-map', '1:a', '-c', 'copy', '-movflags', '+faststart', out], check=True)
        for j in jobs: os.remove(j[4])
        os.remove(out + '.txt')
