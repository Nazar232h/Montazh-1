"""Вертикальный мини-клип «я тебя потерял»: монтаж задан в битах.
python3 clip.py MEDIA_DIR OUT.mp4 [--song f.mp3] [--start сек] [--bpm N]
Без песни собирается немой черновик на 90 BPM. С песней темп и первый бит определяются сами."""
import argparse, glob, math, os, subprocess, tempfile
from concurrent.futures import ProcessPoolExecutor
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
W, H, FPS = 1080, 1920, 30
HERE = os.path.dirname(os.path.abspath(__file__))
FOREST, STAGE, TREES, MIRROR = '9e716132', 'e36032b9', '383594c0', 'a67f0f38'
CAM, KID, LAKE, BW, XMAS, NEON = '56c419b4', '8110930e', '8522204b', '5b32c463', 'd4790e31', '8057b977'
# (биты, источник, старт с, скорость, центр x, y, зум от, до, переход: d=наплыв c=склейка f=вспышка)
EDL = [
 (4, CAM,    0,   0,  .47,.48, 1.05,1.35, 'c'),
 (4, FOREST, 23.0,.6, .50,.50, 1.00,1.08, 'd'),
 (4, TREES,  0.2, .8, .55,.50, 1.00,1.06, 'd'),
 (2, MIRROR, 1.0, .7, .50,.45, 1.00,1.05, 'd'),
 (2, MIRROR, 4.0, .7, .50,.45, 1.05,1.10, 'c'),
 (2, NEON,   0,   0,  .50,.45, 1.00,1.12, 'd'),
 (2, BW,     0,   0,  .55,.45, 1.12,1.00, 'c'),
 (2, STAGE,  2.6, .7, .50,.50, 1.00,1.05, 'c'),
 (2, KID,    0,   0,  .38,.40, 1.00,1.15, 'd'),
 (1, STAGE,  5.6, 1., .50,.45, 1.00,1.06, 'f'),
 (1, XMAS,   0,   0,  .36,.55, 1.05,1.15, 'c'),
 (1, MIRROR, 5.6, 1., .50,.40, 1.05,1.10, 'c'),
 (1, LAKE,   0,   0,  .54,.48, 1.10,1.20, 'c'),
 (1, FOREST, 20.0,1., .50,.45, 1.05,1.10, 'f'),
 (1, NEON,   0,   0,  .50,.43, 1.55,1.70, 'c'),
 (1, KID,    0,   0,  .35,.28, 1.90,2.05, 'c'),
 (1, STAGE,  10.6,1., .50,.45, 1.00,1.06, 'c'),
 (4, TREES,  11.5,.8, .45,.50, 1.00,1.10, 'f'),
 (2, TREES,  2.6, .7, .60,.45, 1.00,1.06, 'd'),
 (2, LAKE,   0,   0,  .52,.46, 1.35,1.25, 'c'),
 (4, FOREST, 34.0,.8, .50,.50, 1.00,1.12, 'd'),
 (4, CAM,    0,   0,  .45,.48, 1.70,1.30, 'd'),
]
TITLES = [(4.5, 8, 'я тебя потерял', .22), (41, 44, 'я тебя потерял', .22)]
BEATS = sum(e[0] for e in EDL)
def find(d, key): return glob.glob(os.path.join(d, key + '*'))[0]

def load_song(path, start):
    raw = subprocess.run(['ffmpeg','-v','error','-ss',str(start),'-t','60','-i',path,'-ac','1','-ar','22050','-f','f32le','-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32)
def analyse(x, bpm=None):
    hop, n, sr = 256, 1024, 22050
    fr = np.lib.stride_tricks.sliding_window_view(x, n)[::hop] * np.hanning(n)
    S = np.log1p(50*np.abs(np.fft.rfft(fr, axis=1)))
    o = np.maximum(np.diff(S, axis=0), 0).sum(1)
    o = np.maximum(o - np.convolve(o, np.ones(43)/43, 'same'), 0)
    t = (np.arange(len(o))*hop + hop + n/2)/sr
    best = (-1, 0, 0)
    for b in ([bpm] if bpm else np.arange(66, 132, .1)):      # сила бита как фаза онсетов
        z = (o*np.exp(-2j*np.pi*t*b/60)).sum()
        if abs(z) > best[0]: best = (abs(z), b, z)
    _, b, z = best
    return float(b), float((np.angle(z)/(-2*np.pi) % 1)*60/b)

class Src:
    def __init__(s, path, t0, speed):
        s.v = not path.endswith('.jpg'); s.t0, s.sp = t0, speed
        if s.v:
            s.c = cv2.VideoCapture(path); s.fps = s.c.get(cv2.CAP_PROP_FPS)
            s.c.set(cv2.CAP_PROP_POS_FRAMES, round(t0*s.fps)); s.i = -1; s.f = None
        else: s.f = cv2.imread(path)
    def at(s, t):
        if s.v:
            while s.i < int(max(t,0)*s.sp*s.fps):
                ok, f = s.c.read()
                if not ok: break
                s.f = f; s.i += 1
        return s.f

def frame(src, e, t, dur):
    _, key, _, _, cx, cy, z0, z1, tr = e
    f = src.at(t); h, w = f.shape[:2]
    p = min(max(t/dur,0),1); z = z0 + (z1-z0)*p
    if tr != 'd': z += .07*math.exp(-max(t,0)*9)            # толчок на склейке
    s = max(W/w, H/h)*z; vw, vh = W/s, H/s
    x = cx*w + math.sin(t*1.7)*w*.003; y = cy*h + math.cos(t*1.3)*h*.002
    x = min(max(x, vw/2), w-vw/2); y = min(max(y, vh/2), h-vh/2)
    M = np.float32([[s,0,W/2-x*s],[0,s,H/2-y*s]])
    return cv2.warpAffine(f, M, (W,H), flags=cv2.INTER_LINEAR if s>1 else cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)

def lut():
    v = np.arange(256)/255.; c = v + .10*(v-.5)*4*v*(1-v)
    ch = [c*.93+.030, c*.97+.012, c*1.02+.010]               # BGR: тёплый света, приподнятый чёрный
    return np.clip(np.stack(ch,1)*255,0,255).astype(np.uint8)[None]
def title_layer(txt, y, font):
    im = Image.new('L',(W,H)); d = ImageDraw.Draw(im); f = ImageFont.truetype(font, 128)
    d.text((W/2, H*y), txt, font=f, fill=255, anchor='mm')
    a = np.asarray(im, np.float32)/255
    return a[...,None], (cv2.GaussianBlur(a,(0,0),16)*.75)[...,None]

def render(job):
    a, b, out, media, beat, off, font, total = job
    cv2.setNumThreads(1); L = lut(); rng = np.random.default_rng(a)
    yy, xx = np.mgrid[0:H,0:W].astype(np.float32); r = np.hypot((xx-W/2)/(W*.75),(yy-H/2)/(H*.68))
    vig = np.clip(1.06-.42*r**2.4,.35,1)[...,None].astype(np.float32)
    noise = [cv2.resize(rng.normal(0,5,(H//2,W//2)).astype(np.float32),(W,H))[...,None] for _ in range(6)]
    leak = np.exp(-((xx/W-1.05)**2*5+(yy/H-.3)**2*3))[...,None]*np.float32([60,130,255])
    tl = [title_layer(q, y, font) for _,_,q,y in TITLES]
    st = []; q = 0
    for i,e in enumerate(EDL): st.append(0 if i==0 else off+q*beat); q += e[0]
    st.append(total); srcs = {}
    p = subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
        '-c:v','libx264','-preset','veryfast','-crf','24','-threads','1','-pix_fmt','yuv420p',out], stdin=subprocess.PIPE)
    X = .45
    def get(i, t):
        if i not in srcs: srcs[i] = Src(find(media, EDL[i][1]), EDL[i][2], EDL[i][3])
        return frame(srcs[i], EDL[i], t-st[i], st[i+1]-st[i])
    for n in range(a, b):
        t = n/FPS; i = max(k for k in range(len(EDL)) if st[k] <= t+1e-6); u = t-st[i]
        im = get(i, t); tr = EDL[i][8]
        if i and tr == 'd' and u < X:
            im = cv2.addWeighted(im, u/X, get(i-1, t), 1-u/X, 0)
        g = cv2.cvtColor(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
        im = cv2.LUT(cv2.addWeighted(im,.84,g,.16,0), L).astype(np.float32)*vig + noise[n%6]
        k = (.9*math.exp(-u*8) if tr=='f' else .35*math.exp(-u*5) if tr=='d' and i else 0)
        if k > .01: im += leak*k*1.3 + (90*k if tr=='f' else 0)
        for (b0,b1,_,_),(ta,sh) in zip(TITLES, tl):
            o = min((t-off-b0*beat)/.5, (off+b1*beat-t)/.4, 1)
            if o > 0: im = im*(1-sh*o); im = im*(1-ta*o)+np.float32([225,240,250])*ta*o
        im *= min(1, t/.5, max(0,(total-t-1/FPS)/1.4))
        p.stdin.write(np.clip(im,0,255).astype(np.uint8).tobytes())
    p.stdin.close(); assert p.wait()==0
    return out

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('media'); ap.add_argument('out')
    ap.add_argument('--song'); ap.add_argument('--start',type=float,default=0); ap.add_argument('--bpm',type=float)
    A = ap.parse_args(); bpm, off = A.bpm or 90, 0.
    if A.song:
        x = load_song(A.song, A.start); bpm, off = analyse(x, A.bpm)
    beat = 60/bpm; total = off+BEATS*beat; N = round(total*FPS)
    if A.song and len(x)/22050 < total: print('ВНИМАНИЕ: песня короче клипа, конец будет без звука')
    print(f'{bpm:.1f} BPM, первый бит {off:.2f}с, длина {total:.1f}с')
    with tempfile.TemporaryDirectory() as T:
        from fontTools.ttLib import TTFont
        f = TTFont(os.path.join(HERE,'../ink_film/neucha.woff2')); f.flavor=None; f.save(T+'/f.ttf')
        k = os.cpu_count(); c = [N*i//k for i in range(k+1)]
        jobs = [(c[i],c[i+1],f'{T}/{i}.mp4',A.media,beat,off,T+'/f.ttf',total) for i in range(k)]
        with ProcessPoolExecutor(k) as ex: parts = list(ex.map(render, jobs))
        open(T+'/l','w').write(''.join(f"file '{q}'\n" for q in parts))
        cmd = ['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',T+'/l']
        if A.song: cmd += ['-ss',str(A.start),'-i',A.song,'-map','0:v','-map','1:a','-af',f'afade=t=out:st={total-1.6}:d=1.6,apad','-c:a','aac','-b:a','192k','-t',str(N/FPS)]
        subprocess.run(cmd+['-c:v','copy','-movflags','+faststart',A.out], check=True)
