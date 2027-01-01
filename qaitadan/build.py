"""3:4 edit for Ninety One - Қайтадан.  usage: build.py SOURCE.mp4 OUT.mp4 [workdir] [--sheet]"""
import sys, os, subprocess, glob
from multiprocessing import Pool
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
cv2.setNumThreads(1)
SRC, OUT = sys.argv[1:3]; WORK = sys.argv[3] if len(sys.argv) > 3 else '/tmp/qaitadan'
W, H, FPS, DUR = 1080, 1440, 30, 23.1
N = int(DUR*FPS); BG = (250, 249, 247); CY = 735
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
WHITE, RED, BLUE, PINK, YEL, CRIM = (255,255,255), (255,74,74), (28,62,140), (255,170,205), (255,222,120), (150,0,40)
# text, font, size, centre x, baseline y, colour, in, out, underline, tracking
T = [('Қайтадан', SC, 210, 520, 200, CRIM, .05, 1.9, 0, 0), ('[Ninety One]', MD, 62, 690, 258, BLUE, .3, 1.9, 0, -3),
     ('- білесің бе?', MD, 50, 540, 1046, WHITE, .5, 1.9, 0, -2),
     ('Суынған', SC, 205, 395, 900, WHITE, 2.1, 9.0, 0, 0), ('жүректің', MD, 66, 872, 905, WHITE, 2.85, 9.0, 0, -3),
     ('[ызғарын]', BI, 92, 560, 1000, RED, 4.1, 9.0, 0, -4),
     ('Өз', MD, 78, 250, 830, WHITE, 10.1, 17.0, 0, -3), ('жүрегіммен', SC, 190, 560, 920, WHITE, 10.35, 17.0, 0, 0),
     ('жылытамын', BI, 82, 620, 1012, YEL, 11.4, 17.0, 1, -3),
     ('Ал сен', MD, 70, 290, 800, WHITE, 17.95, 21.95, 0, -3), ('жанымда', SC, 200, 510, 905, WHITE, 18.35, 21.95, 0, 0),
     ('бол', MD, 70, 870, 925, WHITE, 18.95, 21.95, 0, -3), ('[жай ғана]', BI, 84, 560, 1010, PINK, 19.4, 21.95, 0, -4),
     ('алаңдама', SC, 250, 540, 940, WHITE, 22.1, 99, 0, 0)]

def sprite(t):
    """word drawn on its own padded layer, with soft shadow for white-zone legibility"""
    s, fn, size, cx, by, col, *_ , ul, tr = t; F = font(fn, size); P = 90
    w = int(F.getlength(s) + tr*len(s)) + 2*P; h = size*2 + 2*P; base = P + int(size*1.25)
    a = Image.new('L', (w, h), 0); d = ImageDraw.Draw(a)
    if tr:
        x = P
        for c in s: d.text((x, base), c, font=F, fill=255, anchor='ls'); x += F.getlength(c)+tr
    else: d.text((P, base), s, font=F, fill=255, anchor='ls')
    if ul: d.line((P, base+18, w-P, base+18), fill=255, width=5)
    A = np.asarray(a, np.float32)/255
    dark = col in (CRIM, BLUE)
    sh = np.zeros_like(A) if dark else np.clip(np.asarray(a.filter(ImageFilter.GaussianBlur(14)), np.float32)/255*1.0, 0, .6)
    return A, sh, np.array(col, np.float32), cx-w//2, by-base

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
    h, w = im.shape[:2]; ch = int(min(W*h/w, 1120)); top = CY-ch//2
    if i == 0: top = 275
    if top+ch > H: ch = H-top
    # slow push plus a small punch on the beat
    z = max(W/w, ch/h)*(1.012 + .018*u + .05*np.exp(-u*11)); sx = (i % 2*2-1)*.006*u*w*z
    M = np.float32([[z, 0, W/2-w*z/2], [0, z, ch/2-h*z/2]])
    M[0, 2] += np.clip(sx, -(w*z-W)/2, (w*z-W)/2)
    card = cv2.warpAffine(im, M, (W, ch), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    # warm film grade, darker foot under the lyrics
    x = card/255; lum = x.mean(2, keepdims=True); x = lum+(x-lum)*1.08; x = x*.95+.025
    x = x*np.float32([1.03, 1.0, .965]); yy = (np.arange(ch)+top)[:, None, None]
    x *= 1-.42*np.clip((yy-640)/420, 0, 1)
    fr = np.full((H, W, 3), BG, np.float32); fr[top:top+ch] = np.clip(x*255, 0, 255); fr[top:top+ch] += GRAIN[n % 4][top:top+ch]
    for (A, S, col, X, Y), d in zip(SPR, T):
        a = min((t-d[6])/.2, (d[7]-t)/.25, 1)
        if a <= 0: continue
        a = a*a*(3-2*a); dy = int(round(22*(1-a))) if t < d[6]+.3 else 0
        hh, ww = A.shape; X0, Y0 = max(X, 0), max(Y+dy, 0); X1, Y1 = min(X+ww, W), min(Y+dy+hh, H)
        sl = np.s_[Y0-Y-dy:Y1-Y-dy, X0-X:X1-X]; reg = fr[Y0:Y1, X0:X1]
        reg *= 1-S[sl][..., None]*a; al = A[sl][..., None]*a; reg *= 1-al; reg += al*col
    return np.clip(fr, 0, 255).astype(np.uint8)

def chunk(a):
    k, lo, hi = a; f = f'{WORK}/part{k:02d}.mp4'
    p = subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
        '-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-threads','1','-crf','20','-preset','medium','-pix_fmt','yuv420p',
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
