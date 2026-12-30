"""Edit под звук и тайминг референса, родной цвет исходников.
python3 edit_v2.py <папка с 1..4.mp4> <ref.mp4> <out.mp4>"""
import sys, subprocess
from multiprocessing import Pool
import cv2, numpy as np

SRC, REF, OUT = sys.argv[1:4]
FPS, N, TOTAL, FLASH = 30, 1080, 525, 456
CM = 'bt709'
FACE = {1: (.56, .40), 2: (.62, .42), 3: (.60, .52), 4: (.55, .47)}
# (первый кадр, конец, клип, секунда исходника, крупность, стиль); кадры склеек как в референсе
S = [
 (4, 18, 4, 27.25, 1.45, 'hard'),   (18, 34, 4, 28.05, 1.45, 'wipe'),
 (34, 75, 1, 16.75, 1.30, 'strobe'),
 (75, 89, 2, 15.10, 1.0, 'hard'),   (89, 117, 2, 15.60, 1.4, 'punch'),
 (117, 138, 1, 12.10, 1.0, ''),     (145, 188, 3, 9.00, 1.0, ''),
 (188, 202, 4, 9.90, 1.6, ''),      (202, 230, 2, 12.20, 1.0, 'strobe'),
 (230, 244, 4, 20.30, 1.3, 'hard'), (244, 260, 3, 1.70, 1.0, 'wipe'),
 (260, 301, 1, 8.50, 1.1, 'strobe'),
 (301, 315, 3, 20.60, 1.0, 'hard'), (315, 343, 3, 21.15, 1.2, 'punch'),
 (343, 364, 4, 35.90, 1.0, ''),     (371, 414, 2, 2.40, 1.0, ''),
 (414, 430, 1, 0.20, 1.0, ''),      (430, 456, 3, 16.60, 1.05, 'strobe'),
]
WHITE = {138, 364, 365}

def read(clip, t, n):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', f'{SRC}/{clip}.mp4', '-frames:v', str(n),
        '-vf', f'scale=in_color_matrix={CM}:flags=accurate_rnd+full_chroma_int,format=bgr24', '-f', 'rawvideo', '-'],
        capture_output=True, check=True).stdout
    return np.frombuffer(p, np.uint8).reshape(-1, 960, 1280, 3)

def between(a, b, w, cache, key):                # плавное замедление по оптическому потоку
    if w < .04: return a
    if w > .96: return b
    if key not in cache:
        g = [cv2.cvtColor(cv2.resize(f, (640, 480)), cv2.COLOR_BGR2GRAY) for f in (a, b)]
        d = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
        cache[key] = [cv2.resize(d.calc(*p, None), (1280, 960)) * 2 for p in (g, g[::-1])]
    f, r = cache[key]
    y, x = np.mgrid[0:960, 0:1280].astype(np.float32)
    A = cv2.remap(a, x - f[..., 0]*w, y - f[..., 1]*w, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    B = cv2.remap(b, x - r[..., 0]*(1-w), y - r[..., 1]*(1-w), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return cv2.addWeighted(A, 1 - w, B, w, 0)

def shot(i):
    a, b, clip, t, sc, st = S[i]; n = b - a
    pos = np.concatenate([[0], np.cumsum(.6 + 1.3 * np.exp(-np.arange(n - 1) / 4))])  # быстро -> слоумо
    raw = read(clip, t, int(pos[-1]) + 2)
    H, W = 960, 1280
    det = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    fx, fy = FACE[clip]; pts = []
    for f in raw[::4]:
        g = cv2.resize(cv2.equalizeHist(f[..., 1]), None, fx=.5, fy=.5)
        for (x, y, w, h) in det.detectMultiScale(g, 1.1, 6, minSize=(60, 60)):
            q = ((x + w/2) / (W/2), (y + h/2) / (H/2))
            if abs(q[0]-fx) < .15 and abs(q[1]-fy) < .17: pts.append(q)
    if len(pts) >= 2: fx, fy = np.median(pts, 0)
    hard, punch, out, cache = 'hard' in st, 'punch' in st, [], {}
    nxt_wipe = i + 1 < len(S) and 'wipe' in S[i+1][5]
    for k in range(n):
        j = min(int(pos[k]), len(raw) - 2)
        f = between(raw[j], raw[j+1], float(min(pos[k] - j, 1)), cache, j)
        e = np.exp(-k / (3.0 if hard else 4.0))
        z = sc * (1 + (.55 if hard else .10 if punch else .28) * e + .05 * (1 - k / n))
        side = H / z
        cx = np.clip(fx * W, side/2, W - side/2); cy = np.clip(fy * H + side * .10, side/2, H - side/2)
        M = np.float32([[N/side, 0, N/2 - cx*N/side], [0, N/side, N/2 - cy*N/side]])
        im = cv2.warpAffine(f, M, (N, N), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        if not punch and e > .06:
            im = cv2.GaussianBlur(im, (0, 0), .5 + 15 * e)
            if hard and int(170 * e) > 3: im = cv2.blur(im, (1, int(170 * e) | 1))
        fade = min(1, (n - k) / 6) ** .8                  # только затемнение перед склейкой, цвет не трогаем
        if fade < 1: im = (im * fade).astype(np.uint8)
        if 'strobe' in st and k in (1, 3, 7, 11, 15): im = im * 0
        if 'wipe' in st and k == 0: im[N//2:] = 0
        if nxt_wipe and k == n - 1: im[:N//2] = 0
        out.append(im)
    return a, len(pts), out

if __name__ == '__main__':
    cv2.setNumThreads(1)
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{N}x{N}',
        '-r', str(FPS), '-i', '-', '-i', REF, '-map', '0:v', '-map', '1:a',
        '-vf', f'scale=out_color_matrix={CM}:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p',
        '-colorspace', CM, '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv',
        '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-c:a', 'copy', '-t', str(TOTAL / FPS),
        '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
    cur = 0
    def fill(to):
        global cur
        while cur < to:
            v = 1. if cur in WHITE else max(0, 1 - max(0, cur - FLASH - 3) / 19) if cur >= FLASH else 0.
            ff.stdin.write(np.full((N, N, 3), int(255 * v), np.uint8).tobytes()); cur += 1
    with Pool(4) as p:
        for a, nf, fr in p.imap(shot, range(len(S))):
            fill(a); print(a, 'лиц:', nf, end=' | ')
            for f in fr: ff.stdin.write(f.tobytes())
            cur += len(fr)
    fill(TOTAL); ff.stdin.close(); sys.exit(ff.wait())
