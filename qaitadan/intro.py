"""Photo intro in front of the edit.  usage: intro.py PHOTO.png MASK.png SOURCE.mp4 BODY.mp4 OUT.mp4 WORK [--sheet OUT.png]"""
import sys, subprocess, wave
from multiprocessing import Pool
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import os; cv2.setNumThreads(1)
PHOTO, MASK, SRC, BODY, OUT, WORK = sys.argv[1:7]
HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS, LEN = 1080, 1440, 30, 92/30            # six beats of the song
BG = np.float32([250, 249, 247]); CW, CH, TOP = 800, 740, 210; L = (W-CW)//2
CRIM, BLUE = np.float32([150, 0, 40]), np.float32([28, 62, 140])
ease = lambda t, a, b: (lambda x: x*x*(3-2*x))(float(np.clip((t-a)/(b-a), 0, 1)))
def back(t, a, b):
    x = float(np.clip((t-a)/(b-a), 0, 1))-1; return 1+2.7*x**3+1.7*x**2

def old(x, warm=1.):
    x = cv2.GaussianBlur(x, (0, 0), .8); lum = x.mean(2, keepdims=True); x = lum+(x-lum)*.8
    return np.float32([.115, .088, .08])+x*np.float32([.90, .84, .75])

def prep():
    im = np.asarray(Image.open(PHOTO).convert('RGB')); m = np.asarray(Image.open(MASK).convert('L')).copy()
    k = im.shape[1]/2000; x0, y0, x1, y1 = [int(v*k) for v in (400, 130, 1477, 1126)]; y1 = min(y1, im.shape[0])
    cv2.fillPoly(m, [np.int32(np.array([(1270, 930), (1318, 930), (1394, 1130), (1270, 1130)])*k)], 255, cv2.LINE_AA)   # gap between arm and mic stand
    m[:, int(1398*k):] = 0                        # chair in the corner is not part of the cut-out
    im, m = im[:, x0:x1], m[:, x0:x1]; s = CH/(y1-y0)
    size = (CW, int(im.shape[0]*s)); sm = cv2.resize(im, size, interpolation=cv2.INTER_AREA); mm = cv2.resize(m, size, interpolation=cv2.INTER_AREA)
    b = min(int(round(y1*s)), sm.shape[0]); a = b-CH
    full = sm[a:b].astype(np.float32)/255
    lift = lambda x: np.clip(x, 0, 1)**.78
    hole = cv2.dilate((mm > 20).astype(np.uint8)*255, np.ones((15, 15)))
    q = cv2.inpaint(cv2.resize(sm, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA), cv2.resize(hole, None, fx=.25, fy=.25, interpolation=cv2.INTER_NEAREST), 9, cv2.INPAINT_TELEA)
    plate = cv2.GaussianBlur(cv2.resize(q, size), (0, 0), 5)[a:b].astype(np.float32)/255
    me = sm[:b].astype(np.float32)/255; al = mm[:b].astype(np.float32)/255
    al = np.clip((al-.25)/.6, 0, 1)
    ring = cv2.GaussianBlur(cv2.dilate((al > .5).astype(np.float32), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (19, 19))), (0, 0), 1.2)
    return old(lift(full)), old(lift(plate)), old(lift(me)), al, ring

def text(s, f, size, cx, by, fit=960):
    F = ImageFont.truetype(f'{HERE}/fonts/{f}.ttf', size)
    while F.getlength(s) > fit: size -= 2; F = ImageFont.truetype(f'{HERE}/fonts/{f}.ttf', size)
    a = Image.new('L', (W, H), 0); ImageDraw.Draw(a).text((cx, by), s, font=F, fill=255, anchor='ms'); return np.asarray(a, np.float32)/255

def init():
    global D, T1, T2, G
    D = prep(); T1 = text('Ностальгияны', 'QaitadanScript', 215, 540, 1150); T2 = text('[сезін]', 'MontserratAlternates-BoldItalic', 104, 640, 1275)
    G = [np.random.default_rng(i).normal(0, 7, (H, W, 1)).astype(np.float32) for i in range(4)]

def warp(img, cx, cy, scale, rot, ox, oy):
    """source point (ox, oy) lands on (cx, cy)"""
    M = cv2.getRotationMatrix2D((ox, oy), rot, scale); M[:, 2] += (cx-ox, cy-oy)
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC, borderValue=0)

def render(n):
    t = n/FPS; full, plate, me, al, ring = D; st = int(t*12)/12; rng = np.random.default_rng(n//2)
    fr = np.tile(BG, (H, W, 1)).copy()
    d = ease(t, .18, .62); pop = back(t, 1.25, 1.62) if t > 1.25 else 0
    rot = -8+6.4*d+.35*np.sin(st*5); sc = 1.22-.22*d; cx, cy = W/2, TOP+CH/2-90*(1-d)
    if t > .18:
        dev = ease(t, .45, 1.25)                    # print develops out of milky white
        card = full*(1-ease(t, 1.2, 1.32))+plate*ease(t, 1.2, 1.32)
        g = card.mean(2, keepdims=True); card = (g+(card-g)*dev)*(.18+.82*dev)+(1-dev)*np.float32([.80, .76, .70])
        yy, xx = np.mgrid[-1:1:CH*1j, -1:1:CW*1j].astype(np.float32); card *= (1-.28*np.clip((xx**2+yy**2)/2, 0, 1)**1.4)[..., None]
        leak = np.exp(-((xx+1.05)/.4)**2-((yy-.8*np.sin(t*1.3))/.8)**2)*.34
        card = 1-(1-np.clip(card, 0, 1))*(1-leak[..., None]*np.float32([1, .45, .12]))
        B = 26; pr = np.full((CH+2*B, CW+2*B, 3), 1., np.float32); pr[B:-B, B:-B] = card      # white print border
        a = warp(np.ones(pr.shape[:2], np.float32), cx, cy, sc, rot, pr.shape[1]/2, pr.shape[0]/2)
        sh = cv2.GaussianBlur(np.roll(a, 14, 0), (0, 0), 18)[..., None]; op = ease(t, .18, .3)
        fr *= 1-.30*sh*op
        c = warp(pr, cx, cy, sc, rot, pr.shape[1]/2, pr.shape[0]/2)*255; a = a[..., None]*op; fr = fr*(1-a)+np.clip(c, 0, 255)*a
    if pop > 0:                                      # cut-out steps out of the print
        z = 1+.085*pop; r = rot+1.6*pop+.9*np.sin(st*4)*min(pop, 1); bx, by = W/2, TOP+CH
        k = dict(cx=bx, cy=by+2, scale=z, rot=r, ox=CW/2, oy=me.shape[0])
        R, A, C = warp(ring, **k), warp(al, **k), warp(me, **k); lim = np.clip((TOP+CH+2-np.arange(H))/2, 0, 1)[:, None]
        R = np.clip(R, 0, 1)*lim*min(pop, 1); A = np.clip(A, 0, 1)*lim
        sh = cv2.GaussianBlur(np.roll(R, (10, 8), (0, 1)), (0, 0), 12)*lim; fr *= 1-.32*sh[..., None]
        R, A = R[..., None], A[..., None]; fr = fr*(1-R)+np.float32([255, 253, 248])*R; fr = fr*(1-A)+np.clip(C, 0, 1)*255*A
    f = np.exp(-max(t-.12, 0)*9)*(t >= .12)+ease(t, LEN-.28, LEN-.03)      # shutter flash, then burn into the song
    f = float(np.clip(f, 0, 1)); fr = fr*(1-f)+BG*f
    wx = np.clip((-60+1200*ease(t, .85, 1.75)-np.arange(W))/60, 0, 1)   # handwritten reveal
    a = (T1*wx)[..., None]; fr = fr*(1-a)+CRIM*a
    a = T2*ease(t, 1.75, 1.95); a = np.roll(a, int(22*(1-ease(t, 1.75, 1.95))), 0)[..., None]; fr = fr*(1-a)+BLUE*a
    fr[:TOP+CH+30] += G[n % 4][:TOP+CH+30]*.75*(t > .18); fr[TOP+CH+30:] += G[n % 4][TOP+CH+30:]*.15
    for _ in range(rng.integers(1, 4)):
        p = (int(rng.integers(L, L+CW)), int(rng.integers(TOP, TOP+CH))); cv2.ellipse(fr, p, (int(rng.integers(1, 8)), 1), int(rng.integers(0, 180)), 0, 360, (236., 226., 208.), -1, cv2.LINE_AA)
    return np.clip(fr, 0, 255).astype(np.uint8)

def sound():
    sr = 44100; raw = subprocess.run(['ffmpeg','-v','error','-i',SRC,'-vn','-ac','2','-ar',str(sr),'-f','s16le','-'], capture_output=True, check=True).stdout
    y = np.frombuffer(raw, np.int16).reshape(-1, 2).astype(np.float32)/32768; n = int(round(LEN*sr)); rng = np.random.default_rng(1)
    g = y[int(.06*sr):int(.44*sr)]; g = np.concatenate([g, g[::-1]]); pad = np.zeros((n+len(g)*2, 2), np.float32)   # song's own opening chord, held
    w = np.hanning(len(g))[:, None]
    for p in range(0, n+len(g), len(g)//2): pad[p:p+len(g)] += (g*w)[:max(0, len(pad)-p)]
    pad = pad[len(g)//2:len(g)//2+n]; out = pad*np.clip(np.arange(n)/sr/1.6, 0, 1)[:, None]
    def hit(at, amp, dec, f):
        m = int(.12*sr); e = np.exp(-np.arange(m)/sr/dec); x = (rng.normal(0, 1, m)*.5+np.sin(2*np.pi*f*np.arange(m)/sr))*e*amp; i = int(at*sr); out[i:i+m] += x[:, None]
    hit(.12, .22, .006, 1900); hit(.19, .16, .009, 1200)                 # camera shutter
    hit(1.27, .10, .02, 320)
    for q in np.arange(.5, LEN-.1, 1/12): hit(q, .012, .004, 2600)       # projector ticks
    full = np.concatenate([out, y[:int(23.1*sr)]]); 
    with wave.open(f'{WORK}/mix.wav', 'wb') as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(sr); f.writeframes((np.clip(full, -1, 1)*32767).astype(np.int16).tobytes())

if __name__ == '__main__':
    N = round(LEN*FPS)
    with Pool(os.cpu_count(), init) as p:
        if '--sheet' in sys.argv:
            s = np.concatenate([cv2.resize(f, (540, 720), interpolation=cv2.INTER_AREA) for f in p.map(render, [8, 16, 30, 40, 52, 75])], 1); Image.fromarray(s).save(sys.argv[-1]); sys.exit()
        e = subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv',
            '-c:v','libx264','-crf','20','-preset','medium','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',f'{WORK}/intro.mp4'], stdin=subprocess.PIPE)
        for f in p.imap(render, range(N), chunksize=2): e.stdin.write(f.tobytes())
        e.stdin.close(); assert e.wait() == 0
    sound()
    open(f'{WORK}/il.txt', 'w').write(f"file '{WORK}/intro.mp4'\nfile '{os.path.abspath(BODY)}'\n")
    subprocess.run(['ffmpeg','-v','error','-y','-i',f'{WORK}/intro.mp4','-i',BODY,'-i',f'{WORK}/mix.wav','-filter_complex','[0:v][1:v]concat=n=2:v=1[v]','-map','[v]','-map','2:a',
        '-c:v','libx264','-crf','21','-preset','fast','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-movflags','+faststart',OUT], check=True)
