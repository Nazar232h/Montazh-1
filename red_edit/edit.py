"""Мультикам-edit 1:1 под бит. python3 edit.py <папка с 1..4.mp4> <out.mp4>"""
import sys, subprocess
from multiprocessing import Pool
import cv2, numpy as np

SRC, OUT = sys.argv[1], sys.argv[2]
FPS, N, T0, END, TAIL = 30, 1080, 9.91, 28.74, 1.5
OFF = {1: .05, 2: 0, 3: 0, 4: 0}          # сдвиг дорожек относительно песни
FACE = {1: (.56, .40), 2: (.62, .42), 3: (.60, .52), 4: (.55, .47)}  # запасной центр лица
# (время в песне, клип, крупность, стили, [источник, скорость] для немых перебивок)
S = [
 (9.91, 4, 1.55, 'hard'),        (10.51, 1, 1.12, 'wipe'),
 (11.54, 3, 1.0, 'strobe'),      (12.27, 1, 1.0, ''),
 (13.44, 2, 1.1, ''),            (13.89, 4, 1.45, ''),
 (14.63, 2, 1.0, 'hard'),        (15.80, 2, 1.4, 'bw punch'),
 (16.24, 3, 1.05, ''),           (16.97, 1, 1.35, 'strobe'),
 (17.57, 2, 1.05, ''),           (18.16, 3, 1.25, 'bw punch'),
 (18.60, 1, 1.05, 'strobe'),
 (19.33, 3, 1.0, 'hard flash'),  (19.92, 4, 1.35, 'wipe'),
 (20.96, 3, 1.05, 'strobe'),     (21.69, 4, 1.3, 'hard'),
 (22.86, 3, 1.08, 'bw punch'),   (23.30, 4, 1.8, ''),
 (24.06, 3, 1.0, 'hard', 1.9, .6), (24.62, 4, 1.25, 'wipe'),
 (25.66, 4, 1.8, ''),            (26.40, 1, 1.4, 'strobe', 16.9, .6),
 (26.98, 4, 1.5, 'hard'),        (28.01, 4, 2.1, 'bw punch'),
]
F = lambda t: round((t - T0) * FPS)
yy, xx = np.mgrid[0:N, 0:N].astype(np.float32) / (N - 1) * 2 - 1

def vignette(px, py):                                      # пятно света вокруг лица, фон в темноту
    d = np.sqrt(((xx - px) / 1.0) ** 2 + ((yy - py) / 1.25) ** 2)
    return (.20 + .80 * np.exp(-(d / .78) ** 2.6))[..., None]

def grade(img, bw):
    x = img.astype(np.float32) / 255                       # BGR
    g, r = x[..., 1], x[..., 2]
    # свет в комнате красный, синий канал почти пуст и в блоках: яркость берём из R+G
    y = np.clip((.50 * g + .42 * r - .05) / .80, 0, 1) ** 1.35
    y = y * y * (3 - 2 * y) * .5 + y * .5                  # контраст
    y = y / (1 + .30 * y) * 1.45                           # мягкие света
    if bw: return np.repeat(np.clip(y * 1.12, 0, 1)[..., None], 3, 2)
    s = cv2.resize(x, (N // 4, N // 4), interpolation=cv2.INTER_AREA)
    s = cv2.GaussianBlur(s, (0, 0), 2.5)                   # цвет сглажен, сетка сжатия уходит
    wb = s * np.float32([2.25, 1.32, .86])                  # снять красную заливку
    c = np.clip(wb / (wb.mean(-1, keepdims=True) + .02), .35, 1.9)
    c = cv2.resize(1 + (c - 1) * .42, (N, N), interpolation=cv2.INTER_LINEAR)
    return np.clip(y[..., None] * c, 0, 1)

def shot(i):
    s = S[i]; t, clip, sc, st = s[:4]
    a = F(t); b = F(S[i+1][0]) if i + 1 < len(S) else F(END); n = b - a
    src, sp = s[4:] if len(s) > 4 else (T0 + a / FPS, 1)
    cap = cv2.VideoCapture(f'{SRC}/{clip}.mp4')
    p0 = round((src + OFF[clip]) * FPS); cap.set(cv2.CAP_PROP_POS_FRAMES, p0)
    raw = []
    for _ in range(int(n * sp) + 2):
        ok, f = cap.read()
        if not ok: break
        raw.append(f)
    H, W = raw[0].shape[:2]
    det = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    fx, fy = FACE[clip]; pts = []
    for f in raw[::4]:
        g = cv2.resize(cv2.equalizeHist(f[..., 1]), None, fx=.5, fy=.5)
        for (x, y, w, h) in det.detectMultiScale(g, 1.1, 6, minSize=(60, 60)):
            q = ((x + w/2) / (W/2), (y + h/2) / (H/2))
            if abs(q[0]-fx) < .15 and abs(q[1]-fy) < .17: pts.append(q)
    if len(pts) >= 2: fx, fy = np.median(pts, 0)
    out = []
    hard, punch = 'hard' in st, 'punch' in st
    for k in range(n):
        u = k * sp; j = min(int(u), len(raw) - 1); f = raw[j]
        if sp != 1 and j + 1 < len(raw): f = cv2.addWeighted(f, 1-(u-j), raw[j+1], u-j, 0)
        e = np.exp(-k / (3.2 if hard else 4.0))
        z = sc * (1 + (.55 if hard else .10 if punch else .28) * e + .05 * (1 - k / n))
        side = H / z
        cx = np.clip(fx * W, side/2, W - side/2)
        cy = np.clip(fy * H + side * .10, side/2, H - side/2)   # лицо чуть выше центра
        M = np.float32([[N/side, 0, N/2 - cx*N/side], [0, N/side, N/2 - cy*N/side]])
        im = cv2.warpAffine(f, M, (N, N), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        if not punch and e > .06:
            im = cv2.GaussianBlur(im, (0, 0), 1 + 15 * e)
            if hard:
                L = int(170 * e) | 1
                if L > 3: im = cv2.blur(im, (1, L))
        else:
            im = cv2.addWeighted(im, 1.45, cv2.GaussianBlur(im, (0, 0), 2.2), -.45, 0)
        g = grade(im, 'bw' in st) * vignette((fx*W-cx)/side*2, (fy*H-cy)/side*2 + .12)
        fade = min(1, (n - k) / 6) ** .8                         # провал в чёрное перед битом
        g = g * (.95 + .38 * np.exp(-k / 6)) * fade
        if 'flash' in st: g = g + .85 * np.exp(-k / 2.5)
        if 'strobe' in st and k < 16 and k in (1, 3, 7, 11, 15): g = g * 0
        if 'wipe' in st:
            if k == 0: g[N//2:] = 0
        if i + 1 < len(S) and 'wipe' in S[i+1][3] and k == n - 1: g[:N//2] = 0
        out.append((np.clip(g, 0, 1) * 255).astype(np.uint8))
    return i, len(pts), out

if __name__ == '__main__':
    cv2.setNumThreads(1)
    dur = END - T0 + TAIL
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24',
        '-s', f'{N}x{N}', '-r', str(FPS), '-i', '-', '-ss', str(T0), '-t', str(dur), '-i', f'{SRC}/4.mp4',
        '-map', '0:v', '-map', '1:a', '-af', f'afade=t=in:d=0.04,afade=t=out:st={END-T0}:d={TAIL-.1}:curve=qsin',
        '-vf', 'noise=c0s=4:c0f=t', '-c:v', 'libx264', '-crf', '20', '-preset', 'medium', '-maxrate', '14M', '-bufsize', '20M', '-pix_fmt', 'yuv420p',
        '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
    with Pool(4) as p:
        for i, nf, fr in p.imap(shot, range(len(S))):
            print(i, S[i][:2], len(fr), 'лиц:', nf)
            for f in fr: ff.stdin.write(f.tobytes())
    for k in range(int(TAIL * FPS)):                             # белая вспышка -> чёрное
        v = max(0, 1 - max(0, k - 2) / 20)
        ff.stdin.write(np.full((N, N, 3), (255*v, 246*v, 248*v), np.uint8).tobytes())
    ff.stdin.close(); sys.exit(ff.wait())
