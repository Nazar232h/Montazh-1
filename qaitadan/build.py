"""3:4 edit for Ninety One - Қайтадан.  usage: build.py SOURCE.mp4 OUT.mp4 [workdir] [--sheet]"""
import sys, os, subprocess, glob
from multiprocessing import Pool
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
cv2.setNumThreads(1)
SRC, OUT = sys.argv[1:3]; WORK = sys.argv[3] if len(sys.argv) > 3 else '/tmp/qaitadan'
W, H, FPS, DUR = 1080, 1440, 30, 23.1
N = int(DUR*FPS); BG = (250, 249, 247); CY = 520
HERE = os.path.dirname(os.path.abspath(__file__))
# (start on the beat, source time, moving footage?)
CUTS = [(0, 22.30, 0), (1.15, 21.95, 0), (1.66, 16.40, 1), (3.65, 19.75, 0), (4.16, 9.90, 0), (4.67, 10.30, 0),
        (5.15, 12.70, 0), (5.66, 7.62, 1), (7.17, 5.65, 0), (7.68, 10.70, 0), (8.16, 6.75, 0), (8.67, 13.50, 0),
        (9.15, 0.62, 0), (9.66, 11.50, 0), (10.18, 3.27, 1), (11.68, 18.87, 0), (12.16, 20.50, 0), (12.67, 13.90, 0),
        (13.18, 14.23, 0), (13.66, 14.80, 1), (15.17, 11.90, 0), (15.65, 9.53, 0), (16.16, 19.37, 0), (16.67, 19.10, 0),
        (17.15, 7.12, 0), (17.66, 0.20, 0), (18.14, 1.25, 1), (19.65, 22.75, 0), (20.16, 20.83, 1), (20.67, 6.00, 0),
        (21.18, 0.95, 0), (21.66, 23.03, 0), (99, 0, 0)]
font = lambda n, s: ImageFont.truetype(f'{HERE}/fonts/{n}.ttf', s)
SC, MD, SB, BI = 'QaitadanScript', 'MontserratAlternates-Medium', 'MontserratAlternates-SemiBold', 'MontserratAlternates-BoldItalic'
INK, RED, BLUE, PINK, OCH, CRIM = (52,44,44), (206,40,48), (28,62,140), (214,72,128), (205,120,20), (150,0,40)
# all lyrics sit on the white paper under the photo
# text, font, size, centre x, baseline y, colour, in, out, underline, tracking
T = [('Қайтадан', SC, 230, 510, 1180, CRIM, .05, 1.9, 0, 0), ('[Ninety One]', MD, 66, 690, 1262, BLUE, .3, 1.9, 0, -3),
     ('- білесің бе?', MD, 50, 540, 1350, INK, .5, 1.9, 0, -2),
     ('Суынған', SC, 200, 365, 1165, CRIM, 2.1, 9.0, 0, 0), ('жүректің', MD, 68, 868, 1172, INK, 2.85, 9.0, 0, -3),
     ('[ызғарын]', BI, 96, 580, 1290, BLUE, 4.1, 9.0, 0, -4),
     ('Өз', MD, 80, 215, 1065, INK, 10.1, 17.0, 0, -3), ('жүрегіммен', SC, 205, 550, 1180, CRIM, 10.35, 17.0, 0, 0),
     ('жылытамын', BI, 88, 620, 1300, OCH, 11.4, 17.0, 1, -3),
     ('Ал сен', MD, 72, 270, 1050, INK, 17.95, 21.95, 0, -3), ('жанымда', SC, 215, 490, 1175, BLUE, 18.35, 21.95, 0, 0),
     ('бол', MD, 72, 880, 1185, INK, 18.95, 21.95, 0, -3), ('[жай ғана]', BI, 90, 570, 1295, PINK, 19.4, 21.95, 0, -4),
     ('алаңдама', SC, 265, 540, 1210, CRIM, 22.1, 99, 0, 0)]

def sprite(t):
    """word drawn on its own padded layer"""
    s, fn, size, cx, by, col, *_ , ul, tr = t; F = font(fn, size); P = 90
    w = int(F.getlength(s) + tr*len(s)) + 2*P; h = size*2 + 2*P; base = P + int(size*1.25)
    a = Image.new('L', (w, h), 0); d = ImageDraw.Draw(a)
    if tr:
        x = P
        for c in s: d.text((x, base), c, font=F, fill=255, anchor='ls'); x += F.getlength(c)+tr
    else: d.text((P, base), s, font=F, fill=255, anchor='ls')
    if ul: d.line((P, base+18, w-P, base+18), fill=255, width=5)
    A = np.asarray(a, np.float32)/255
    return A, np.array(col, np.float32), cx-w//2, by-base

def frame_src(t): 
    return cv2.cvtColor(cv2.imread(f'{WORK}/f{min(int(round(t*30)), LAST):04d}.png'), cv2.COLOR_BGR2RGB)
LAST = 0
def bbox(t):
    g = frame_src(t); m = g.min(2) < 235; m[1790:] = 0
    c, r = np.where(m.mean(0) > .05)[0], np.where(m.mean(1) > .05)[0]
    return c[0]+4, r[0]+4, c[-1]-4, r[-1]-4

def init(last):
    global LAST, SPR, BOX, GRAIN, CACHE
    LAST = last; SPR = [sprite(t) for t in T]; BOX = [bbox(c[1]+(.1 if c[2] else 0)) for c in CUTS[:-1]]; CACHE = {}
    GRAIN = [np.random.default_rng(i).normal(0, 3.2, (H, W, 1)).astype(np.float32) for i in range(4)]

def render(n):
    t = n/FPS; i = max(k for k, c in enumerate(CUTS) if c[0] <= t + 1e-3); t0, ts, mov = CUTS[i]; u = t-t0
    im = frame_src(ts+u if mov else ts); x0, y0, x1, y1 = BOX[i]; im = im[y0:y1, x0:x1]
    h, w = im.shape[:2]
    # landscape photos go edge to edge, squares and portraits become prints on the paper
    cw = W if w/h > 1.3 else int(np.clip(860*w/h, 760, 960)); ch = int(min(cw*h/w, 860)); top, left = CY-ch//2, (W-cw)//2
    rng = np.random.default_rng(n//2)                       # 15 fps projector wobble
    z = max(cw/w, ch/h)*(1.02 + .016*u); jx, jy = rng.normal(0, .9, 2)
    M = np.float32([[z, 0, cw/2-w*z/2+jx], [0, z, ch/2-h*z/2+jy]])
    x = cv2.warpAffine(im, M, (cw, ch), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)/255
    # old print: soft lens, halation, faded warm colour
    x = cv2.GaussianBlur(x, (0, 0), 1.1)
    sm = cv2.resize(x, (cw//8, ch//8), interpolation=cv2.INTER_AREA); glow = cv2.GaussianBlur(np.clip(sm-.45, 0, 1), (0, 0), 7)
    x = 1-(1-np.clip(x, 0, 1))*(1-np.clip(cv2.resize(glow, (cw, ch))*np.float32([.75, .48, .3]), 0, 1))
    lum = x.mean(2, keepdims=True); x = lum+(x-lum)*.76
    x = np.float32([.135, .10, .095]) + x*np.float32([.865, .82, .72])
    yy, xx = np.mgrid[-1:1:ch*1j, -1:1:cw*1j].astype(np.float32)
    x *= (1-.30*np.clip((xx**2+yy**2)/2, 0, 1)**1.4)[..., None]
    # light leak drifting along one edge
    side = 1 if i % 2 else -1; leak = np.exp(-((xx-side*1.08)/.34)**2-((yy-.9*np.sin(t*.9+i))/.8)**2)*(.30+.08*np.sin(t*5))
    x = 1-(1-np.clip(x, 0, 1))*(1-leak[..., None]*np.float32([1, .45, .12]))
    x *= 1+rng.normal(0, .012)                              # exposure flicker
    x += GRAIN[n % 4][:ch, :cw]*2.6/255
    x += .55*np.exp(-u*16)*np.float32([1, .86, .66])*(i > 0)  # burnt frame at each splice
    x8 = np.ascontiguousarray((np.clip(x, 0, 1)*255).astype(np.uint8))
    for _ in range(rng.integers(1, 5)):                     # dust
        p = (int(rng.integers(0, cw)), int(rng.integers(0, ch))); c = (236, 226, 208) if rng.random() < .7 else (40, 30, 28)
        cv2.ellipse(x8, p, (int(rng.integers(1, 9)), 1), int(rng.integers(0, 180)), 0, 360, c, -1, cv2.LINE_AA)
    if rng.random() < .25: q = int(rng.integers(0, cw)); cv2.line(x8, (q, 0), (q+2, ch), (225, 210, 190), 1, cv2.LINE_AA)
    fr = np.full((H, W, 3), BG, np.float32); fr += GRAIN[n % 4]*.35
    fr[top:top+ch, left:left+cw] = x8
    for (A, col, X, Y), d in zip(SPR, T):
        a = min((t-d[6])/.2, (d[7]-t)/.25, 1)
        if a <= 0: continue
        a = a*a*(3-2*a); dy = int(round(22*(1-a))) if t < d[6]+.3 else 0
        hh, ww = A.shape; X0, Y0 = max(X, 0), max(Y+dy, 0); X1, Y1 = min(X+ww, W), min(Y+dy+hh, H)
        sl = np.s_[Y0-Y-dy:Y1-Y-dy, X0-X:X1-X]; reg = fr[Y0:Y1, X0:X1]
        al = A[sl][..., None]*a; reg *= 1-al; reg += al*col
    k = np.clip(t/.35, 0, 1); fr = fr*k+np.float32(BG)*(1-k)   # opens from white
    return np.clip(fr, 0, 255).astype(np.uint8)

def chunk(a):
    k, lo, hi = a; f = f'{WORK}/part{k:02d}.mp4'
    p = subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
        '-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-threads','1','-crf','25','-preset','medium','-pix_fmt','yuv420p',
        '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',f], stdin=subprocess.PIPE)
    for n in range(lo, hi): p.stdin.write(render(n).tobytes())
    p.stdin.close(); assert p.wait() == 0
    return f

if __name__ == '__main__':
    os.makedirs(WORK, exist_ok=True)
    if not glob.glob(f'{WORK}/f*.png'):
        subprocess.run(['ffmpeg','-v','error','-i',SRC,'-vf','fps=30','-compression_level','1','-start_number','0',f'{WORK}/f%04d.png'], check=True)
    last = len(glob.glob(f'{WORK}/f*.png'))-1
    if '--sheet' in sys.argv:
        init(last); ims = [Image.fromarray(render(int((c[0]+.3)*FPS))).resize((270, 360)) for c in CUTS[:-1]]
        s = Image.new('RGB', (8*280, 4*370), 'grey')
        for i, m in enumerate(ims): s.paste(m, (i % 8*280, i//8*370))
        s.save(OUT); sys.exit()
    step = 30; jobs = [(k, a, min(a+step, N)) for k, a in enumerate(range(0, N, step))]
    with Pool(os.cpu_count(), init, (last,)) as p: parts = p.map(chunk, jobs, chunksize=1)
    open(f'{WORK}/list.txt', 'w').write(''.join(f"file '{f}'\n" for f in parts))
    subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',f'{WORK}/list.txt','-i',SRC,'-map','0:v','-map','1:a',
        '-c:v','copy','-c:a','aac','-b:a','192k','-t',str(DUR),'-movflags','+faststart',OUT], check=True)
