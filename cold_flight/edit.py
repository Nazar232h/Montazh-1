"""Cold teal flight edit, 1080x1920, 24 fps, cut to one 18.87 s loop of the track.
usage: edit.py CLIPS_DIR MUSIC OUT.mp4 [--preview]
CLIPS_DIR must hold files whose names contain 3663..3667."""
import glob, os, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont

CLIPS, MUSIC, OUT = sys.argv[1:4]
PREV = '--preview' in sys.argv
W, H = (540, 960) if PREV else (1080, 1920)
S = W / 1080
FPS, N = 24, 453
FONT = '/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf'
F = lambda t: round(t * FPS)

# start s, clip, source in-point, speed, zoom from, zoom to, chroma kept (0 = magenta cabin light), gain
SHOTS = [
    (0.000, '3666', 4.0, .8, 1.10, 1.12, 0, 1.15),   # strobe intro (see INTRO)
    (0.875, '3664', 0.4, .5, 1.02, 1.09, .34, .92),
    (3.000, '3663', 7.2, .5, 1.02, 1.08, .34, 1.00),
    (4.810, '3665', 0.0, .4, 1.04, 1.10, .34, .95),
    (6.710, '3663', 3.5, .5, 1.02, 1.08, .34, 1.00),
    (9.310, '3666', 3.6, .8, 1.02, 1.08, 0, 1.15),
    (11.54, '3665', 3.2, .5, 1.04, 1.12, .34, 1.15),
    (13.35, '3664', 5.2, .5, 1.03, 1.08, .34, .92),
    (14.58, '3667', 2.4, .5, 1.03, 1.10, .45, 1.20),
    (16.28, '3666', 7.6, .8, 1.02, 1.12, 0, 1.15),
]
# line -> words as (syllables split by "-", start s of the word, end s of the word)
LINES = [
    [('тоқ-тат-па-саң', 0.0, 1.20), ('дер', 1.28, 1.50), ('ке-зін-де', 1.50, 2.30)],
    [('мен', 2.40, 2.65), ('де', 2.65, 2.92), ('е-сім-ді', 2.92, 3.55), ('біл-мей', 3.60, 4.15), ('ке-тем', 4.20, 4.70)],
    [('бұл', 4.74, 5.15), ('се-зім-ді', 5.20, 5.88), ('еш', 5.92, 6.20), ('се-зім-ге', 6.20, 7.05)],
    [('те-ңеу-ге', 7.12, 7.70), ('де', 7.72, 7.85), ('кел-мей-ді', 7.88, 8.90), ('е-кен', 8.94, 9.40)],
    [('су-ре-тің-нен', 9.46, 10.55), ('кө-зім-ді', 10.64, 11.24), ('ал-май', 11.30, 11.85)],
    [('күн-де', 11.90, 12.32), ('о-сы-лай', 12.36, 12.98)],
    [('ө-зім-ді', 13.04, 13.55), ('ал-дай-мын', 13.60, 14.15)],
    [('та-ба-йық-шы', 14.20, 15.20), ('ау', 15.25, 15.45), ('бір', 15.50, 15.68), ('а-ма-лын', 15.72, 16.45)],
    [('ба-ра', 16.54, 16.98), ('жа-тыр', 17.02, 17.68), ('тө-зім', 17.74, 18.26), ('қал-май', 18.30, 18.70)],
]
def reveal(lines):
    """each syllable adds to the line; an unfinished word ends with a hyphen"""
    out = []
    for line in lines:
        done = ''
        for w, t0, t1 in line:
            syl = w.split('-')
            for j in range(len(syl)):
                out.append((t0 + (t1 - t0) * j / len(syl), done + ''.join(syl[:j + 1]) + ('-' if j + 1 < len(syl) else '')))
            done += ''.join(syl) + ' '
    return out
LATIN = str.maketrans(dict(zip('аәбғгдеёжзийкқлмңнопрстуұүфхһшыіө', ['a', 'ä', 'b', 'ğ', 'g', 'd', 'e', 'io', 'j', 'z', 'i', 'i', 'k', 'q', 'l', 'm', 'ñ', 'n', 'o',
    'p', 'r', 's', 't', 'u', 'ū', 'ü', 'f', 'h', 'h', 'ş', 'y', 'i', 'ö'])))
TEXT = [(t, x.translate(LATIN)) for t, x in reveal(LINES)]

def grab(clip, t0, n, speed):
    """n frames at 1/24 s steps * speed, nearest frame; the 30 fps clip is motion-interpolated to 60."""
    p = glob.glob(f'{CLIPS}/*{clip}*')[0]
    r = 60
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t0), '-t', str(n / FPS * speed + .15), '-i', p, '-vf',
        ('minterpolate=fps=60:mi_mode=mci:me_mode=bidir:me=epzs:vsbmc=0,' if clip == '3666' else '') + f'fps={r},scale={W}:{H}:flags=lanczos', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
    return [a[min(round(i * speed / FPS * r), len(a) - 1)] for i in range(n)]

def zoom(im, z, dx=0, dy=0):
    M = np.float32([[z, 0, W / 2 * (1 - z) + dx * W], [0, z, H / 2 * (1 - z) + dy * H]])
    return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = np.clip(1.12 - .62 * (((xx / W - .5) * 1.5) ** 2 + ((yy / H - .5) * 1.75) ** 2), .32, 1)[..., None]
KN = np.linspace(0, 1, 6)
CURVE = [np.array(c, np.float32) for c in ([.035, .10, .22, .40, .62, .80], [.05, .16, .36, .56, .75, .89], [.075, .22, .44, .64, .81, .92])]

def luma(f): return (f @ np.float32([.30, .55, .15]))
def grade(im, chroma, gain):
    f = im.astype(np.float32) / 255 * gain
    y = luma(f) if chroma else f @ np.float32([.42, .40, .18])
    y = np.clip((y - .04) * 1.05, 0, 1) ** 1.12
    out = np.stack([np.interp(y, KN, c) for c in CURVE], -1).astype(np.float32)
    out += (f - luma(f)[..., None]) * chroma * np.float32([.95, .8, .55])
    if not chroma: out[..., 0] += np.clip(f[..., 0] - f[..., 2] * 1.15 - .16, 0, .5) * .42   # keep the hoodie faintly red
    glow = cv2.GaussianBlur(cv2.resize(np.clip(out - .55, 0, 1), (W // 8, H // 8), interpolation=cv2.INTER_AREA), (0, 0), 90 * S / 8)
    out += cv2.resize(glow, (W, H)) * .55
    return np.clip(out * VIG, 0, 1)

def sepia(g, neg=False):
    y = luma(g)
    if neg: y = 1 - y * 1.05
    y = np.clip(y, 0, 1) ** (1.25 if neg else 1)
    return np.clip(y[..., None] * np.float32([.93, .87, .76]) + np.float32([.035, .03, .02]), 0, 1)
def vblur(g, k):
    k = max(3, int(k * S)); return cv2.blur(g, (1, k))
def hblur(g, k):
    k = max(3, int(k * S)); return cv2.blur(g, (k, 1))
def vstreak(g, k):
    """falling light trails: directional max mixed with directional blur"""
    k = max(3, int(k * S)); d = cv2.dilate(g, np.ones((k, 1), np.uint8), anchor=(0, k - 1))
    return np.clip(vblur(g, k * 1.1 / S) * .72 + cv2.GaussianBlur(d, (3, 3), 0) * .34, 0, 1)
def blocks(g, rng):
    """pixel-tracking glitch: blurred base, sharp offset boxes and scan lines"""
    o = hblur(vblur(g, 70), 50) * 1.05
    for _ in range(26):
        w, h = int(rng.integers(50, 300) * S), int(rng.integers(30, 170) * S)
        x, y = int(rng.integers(0, W - w)), int(rng.integers(0, H - h)); x2 = int(np.clip(x + rng.integers(-160, 160) * S, 0, W - w))
        o[y:y + h, x:x + w] = o[y:y + h, x:x + w] * .35 + g[y:y + h, x2:x2 + w] * .65
        cv2.rectangle(o, (x, y), (x + w, y + h), (.8, .76, .68), max(1, int(2 * S)))
    for _ in range(16):
        y = int(rng.integers(0, H)); x = int(rng.integers(0, W)); cv2.line(o, (0, y), (x, y), (.6, .57, .5), 1); cv2.line(o, (x, 0), (x, y), (.6, .57, .5), 1)
    return np.clip(o, 0, 1)
def streaks(rng):
    o = np.zeros((H, W, 3), np.float32)
    for _ in range(9):
        x, y, l = rng.integers(0, W), rng.integers(0, H), rng.integers(250, 800) * S
        cv2.line(o, (int(x), int(y)), (int(x + l * .62), int(y - l * .78)), (1., .48, .16), int(rng.integers(5, 44) * S) + 1, cv2.LINE_AA)
    return cv2.GaussianBlur(o, (0, 0), 7 * S) * .75

_font = ImageFont.truetype(FONT, round(92 * S * 2))
def text_mask(s, cache={}):
    if s not in cache:
        x0, y0, x1, y1 = _font.getbbox(s); asc, desc = _font.getmetrics()
        im = Image.new('L', (int(_font.getlength(s)) + 20, asc + desc)); ImageDraw.Draw(im).text((10, 0), s, font=_font, fill=255)
        im = im.resize((round(im.width * .82 / 2), im.height // 2), Image.LANCZOS)   # Arial Narrow proportions
        m = np.zeros((H, W), np.float32); a = np.asarray(im, np.float32) / 255
        x, y = (W - a.shape[1]) // 2, (H - a.shape[0]) // 2; m[y:y + a.shape[0], x:x + a.shape[1]] = a
        cache[s] = m[..., None]
    return cache[s]

CUT = [F(s[0]) for s in SHOTS] + [N]

def render(i):
    a, b = CUT[i], CUT[i + 1]
    st, clip, t0, sp, z0, z1, ch, gain = SHOTS[i]
    fr = grab(clip, t0, b - a, sp)
    look = lambda k, z=1, **kw: grade(zoom(fr[k], (z0 + (z1 - z0) * k / max(1, b - a - 1)) * z, **kw), ch, gain)
    if i == 0:
        plane = grade(zoom(grab('3664', .4, 1, 1)[0], 1.1), .34, .9)
        wheel = [grade(zoom(x, 1.25 + .01 * k), .3, 1.1) for k, x in enumerate(grab('3665', 3.6, 6, .5))]
    path = f'{OUT}.{i:02d}.mkv'
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
        '-c:v', 'libx264', '-preset', 'ultrafast', '-threads', '1', '-qp', '10', path], stdin=subprocess.PIPE)
    n = b - a
    for k in range(n):
        g, rng, left = None, np.random.default_rng(1000 * i + k), n - 1 - k
        if i == 0:
            if k in (0, 17, 19): g = np.zeros((H, W, 3), np.float32)
            elif k < 3: g = sepia(look(k))
            elif k == 3: g = blocks(sepia(look(k)), rng)
            elif k < 7: g = look(k)
            elif k < 10: g = np.clip(plane * .62 + look(k, 1.15) * .35 + streaks(np.random.default_rng(5)), 0, 1)
            elif k < 16: g = wheel[k - 10]
            else: g = sepia(look(k), True)
        elif i == 2 and left < 3:      # dim, then grey vertical negative
            g = look(k) * .3 if left == 2 else vblur(vblur(.44 + (.45 - luma(look(k))[..., None]) * .42, 330)[..., None].repeat(3, 2), 90) * np.float32([1, .99, .94])
        elif i == 5 and k == 0: g = sepia(look(k), True)
        elif i == 5 and k >= F(10.80) - a:
            q = k - (F(10.80) - a)
            g = look(k, 1.62, dx=.10, dy=.02) if left < 3 else vstreak(look(k, 1.04), 70 + 9 * q)
        elif i == 6 and left == 0: g = vblur(look(k, dy=.03), 220)
        elif i == 7 and k == 0: g = vblur(look(k, dy=-.03), 260)
        elif i == 7 and k == 1:       # light leak
            r = np.exp(-(((xx / W - .66) / .42) ** 2 + ((yy / H - .38) / .30) ** 2))[..., None]
            g = np.clip(look(k) * .5 + .35 + r * 1.1 * np.float32([.93, 1, 1]), 0, 1)
        elif i == 8 and k == 0: g = np.clip(sepia(look(k), True) * np.float32([1.05, .82, .70]), 0, 1)
        elif i == 8 and left < 3: g = hblur(look(k, dx=.03 * (3 - left)), 160 * (3 - left))
        elif i == 9 and left < 7:
            g = np.zeros((H, W, 3), np.float32) if left in (0, 1, 3, 5) else sepia(look(k), True)
        if g is None:
            g = look(k)
            if 0 < i and k < 3: g = look(k, 1 + .05 * (3 - k) / 3)
        T, s = (a + k + .5) / FPS, ''
        for t, x in TEXT:
            if T >= t: s = x
        black = g.max() == 0
        g = g + rng.normal(0, .016, (H // 2, W // 2, 1)).astype(np.float32).repeat(2, 0).repeat(2, 1) * (not black)
        if s:
            m = text_mask(s); sh = cv2.GaussianBlur(m, (0, 0), 7 * S)[..., None]
            g = g * (1 - .62 * sh); g = g * (1 - m) + m * .97
        p.stdin.write((np.clip(g, 0, 1) * 255 + .5).astype(np.uint8).tobytes())
    p.stdin.close(); assert p.wait() == 0
    return path

if __name__ == '__main__':
    assert max(text_mask(x).any(0).sum() for _, x in TEXT) < W * .9
    assert all(x.isascii() or not any('\u0400' <= c <= '\u04ff' for c in x) for _, x in TEXT)
    cv2.setNumThreads(1); text_mask.__defaults__[0].clear()
    with ProcessPoolExecutor(4) as ex: parts = sorted(ex.map(render, sorted(range(len(SHOTS)), key=lambda i: (SHOTS[i][1] != '3666', CUT[i] - CUT[i + 1]))))   # slowest first
    lst = f'{OUT}.txt'; open(lst, 'w').write(''.join(f"file '{os.path.abspath(p)}'\n" for p in parts))
    d = N / FPS
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-i', MUSIC, '-t', str(d), '-map', '0:v', '-map', '1:a',
        '-af', f'afade=t=out:st={d - .06}:d=0.06', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast' if PREV else 'medium',
        '-crf', '18', '-maxrate', '16M', '-bufsize', '24M', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', OUT], check=True)
    for p in parts + [lst]: os.remove(p)
