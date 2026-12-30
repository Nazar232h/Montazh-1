"""Монтаж: групповой кадр с параллаксом -> портреты с наездом и растворением.
python3 montage.py [out.mp4]          полный рендер
python3 montage.py --still 0 2.6 5    кадры still_*.png для проверки
"""
import subprocess, sys, os
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont

os.chdir(os.path.dirname(os.path.abspath(__file__)))
W, H, FPS = 1920, 1080, 60
BEAT = 60 / 103.36
GROUP = 9 * BEAT            # 5.2 c, затем жёсткая склейка
SHOT = 4 * BEAT             # 2.3 c на портрет
FADE = 0.5
DUR = GROUP + 5 * SHOT
FONT = '../ink_film/neucha.woff2'

# файл, имя (пусто = без подписи), верх и низ кропа в px исходника, x лица в исходнике, x лица в кадре, сторона подписи
SHOTS = [
    ('p1', '', 105, 775, 410, 0.45, 'r'),
    ('p2', '', 85, 735, 415, 0.57, 'l'),
    ('p3', '', 75, 765, 455, 0.44, 'r'),
    ('p4', '', 65, 705, 415, 0.56, 'l'),
    ('p5', '', 75, 750, 415, 0.46, 'r'),
]
# сдвиг слоёв влево за сцену, px: 0 = фон, 1..5 = люди (метки в group_layers.png)
SHIFT = {0: 62, 4: 74, 5: 98, 2: 92, 3: 106, 1: 114}
ORDER = [4, 5, 2, 3, 1]     # от дальнего к ближнему
PRE = 0.77                  # масштаб группового арта к кадру


def blur(a, s): return cv2.GaussianBlur(a, (0, 0), s)


def grade(im):
    """Тёмно-синий ночной тон, цветные волосы остаются."""
    x = im.astype('f4') / 255
    l = x.mean(2, keepdims=True)
    x = np.clip((x - .012) / .988, 0, 1) ** 1.13
    tint = np.array([1.05, .93, .84], 'f4')          # BGR
    return x * (tint * (1 - l * .45) + l * .45) * .97


def build_group():
    im = cv2.imread('assets/group.jpg')
    lab = cv2.imread('assets/group_layers.png', 0)
    im = cv2.resize(im, None, fx=PRE, fy=PRE, interpolation=cv2.INTER_AREA)
    h, w = im.shape[:2]
    # гладкие границы меток на большом масштабе
    soft = np.stack([blur(cv2.resize((lab == i).astype('f4'), (w, h), interpolation=cv2.INTER_CUBIC), 1.5) for i in range(6)])
    big = soft.argmax(0)
    # чёрный контур вокруг фигуры принадлежит ближней фигуре
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))
    for i in ORDER:
        m = cv2.dilate((big == i).astype('u1'), k) > 0
        rank = {0: -1, **{o: n for n, o in enumerate(ORDER)}}
        lower = np.isin(big, [j for j in rank if rank[j] < rank[i]])
        big[m & lower] = i
    rgb = grade(im)
    layers = []
    # фон под людьми: затягиваем размытым свечением
    bg = (cv2.distanceTransform((big == 0).astype('u1'), cv2.DIST_L2, 5) > 55).astype('f4')   # без прядей, иначе двоятся
    acc, wt = np.zeros_like(rgb), np.zeros((h, w, 1), 'f4')
    for s in (6, 25, 80):
        n = blur(bg, s)[..., None]
        acc += blur(rgb * bg[..., None], s) * 10. ** -np.log2(s); wt += n * 10. ** -np.log2(s)
    base = np.where(bg[..., None] > 0, rgb, acc / np.maximum(wt, 1e-7))
    layers.append((base, np.ones((h, w), 'f4'), SHIFT[0]))
    plate = np.where((big == 0)[..., None], rgb, base)
    # пряди и свечение рядом с фигурой едут вместе с ней (под всеми телами)
    dist = np.stack([cv2.distanceTransform((big != i).astype('u1'), cv2.DIST_L2, 5) for i in range(1, 6)])
    near = dist.argmin(0) + 1
    for i in ORDER:
        a = np.clip(2 - dist[i - 1] / 35, 0, 1) * blur((near == i).astype('f4'), 6)
        layers.append((plate, a * a * (3 - 2 * a), SHIFT[i]))
    # тела; заслонённая полоса достраивается инпейнтом
    g8 = (rgb.clip(0, 1) * 255).astype('u1')
    for n, i in enumerate(ORDER):
        front = np.isin(big, ORDER[n + 1:]).astype('u1')
        me = (big == i).astype('u1')
        band = np.zeros_like(me); col = rgb.copy()
        if front.any() and n < 4:
            dme = cv2.distanceTransform(1 - me, cv2.DIST_L2, 5)
            other = ((me == 0) & (front == 0)).astype('u1')
            doth = cv2.distanceTransform(1 - other, cv2.DIST_L2, 5)
            band = ((front > 0) & (dme < 46) & (dme <= doth)).astype('u1')
            rim = cv2.dilate(front, np.ones((11, 11), 'u1'))      # смешанные пиксели у контура не тянем
            hole = (((me == 0) | (rim > 0)) & (dme < 60)).astype('u1')
            inp = blur(cv2.inpaint(g8, hole, 9, cv2.INPAINT_TELEA).astype('f4') / 255, 2.5)
            inp *= np.minimum(1, .13 / np.maximum(inp.max(2, keepdims=True), 1e-4))   # в тени за ближним, без светлых мазков
            col = np.where(hole[..., None] > 0, inp, rgb)
        layers.append((col, blur(((me | band) > 0).astype('f4'), .9), SHIFT[i]))
    return [(np.dstack([c * a[..., None], a]).astype('f4'), s) for c, a, s in layers]


def shade():
    y = np.linspace(0, 1, H, dtype='f4')[:, None, None]
    return 1 - .55 * np.clip((y - .72) / .28, 0, 1) ** 1.6


SH = shade()


def group_frame(L, t):
    p = np.clip(t / GROUP, 0, 1) - .5
    h, w = L[0][0].shape[:2]
    out = np.zeros((H, W, 3), 'f4')
    for im, s in L:
        M = np.float32([[1, 0, (W - w) / 2 - p * s], [0, 1, (H - h) * .5]])
        f = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        out = f[..., :3] + out * (1 - f[..., 3:])
    return out * SH


def build_shot(name, y0, y1, fx, px):
    """Портрет на холсте 16:9 с запасом; края арта растворены в фоне."""
    im = grade(cv2.imread(f'assets/{name}.jpg'))
    h, w = im.shape[:2]
    void = np.array([.034, .014, .009], 'f4')
    e = np.minimum(np.arange(w), np.arange(w)[::-1]).astype('f4')
    a = np.clip(e / 170, 0, 1); a = (a * a * (3 - 2 * a))[None, :, None]
    fig = blur(np.clip(im.max(2) * 6 - .35, 0, 1), 60)[..., None]
    im = np.maximum(im, void) * a + void * (1 - a)
    im = im + fig * (1 - np.clip(im.max(2, keepdims=True) * 5, 0, 1)) * np.array([.085, .035, .015], 'f4') * a
    s = H / ((y1 - y0) * 2)
    M = np.float32([[s, 0, px * W - fx * 2 * s], [0, s, -y0 * 2 * s]])
    return im, M, void, px


def shot_frame(S, u):
    im, M, void, px = S
    z = 1 + .035 * u                                 # медленный наезд
    c = np.array([px * W, H * .62])
    Z = np.float32([[z, 0, c[0] * (1 - z)], [0, z, c[1] * (1 - z)], [0, 0, 1]])
    A = (Z @ np.vstack([M, [0, 0, 1]]))[:2]
    return cv2.warpAffine(im, A, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=void.tolist()) * SH


def caption(text, side):
    if not text: return None
    f = ImageFont.truetype(FONT, 34)
    im = Image.new('L', (W, H)); d = ImageDraw.Draw(im)
    x, anc = (W - 85, 'rs') if side == 'r' else (85, 'ls')
    d.multiline_text((x, H - 130), text, fill=165, font=f, anchor=anc)
    return np.asarray(im, 'f4')[..., None] / 255


L = build_group()
P = [build_shot(n, a, b, fx, px) for n, _, a, b, fx, px, _ in SHOTS]
C = [caption(s[1], s[6]) for s in SHOTS]
rng = np.random.default_rng(1)
GRAIN = [rng.normal(0, .006, (H, W, 1)).astype('f4') for _ in range(8)]


def shot(i, t):
    f = shot_frame(P[i], (t - GROUP - i * SHOT + FADE / 2) / (SHOT + FADE))
    return f if C[i] is None else f * (1 - C[i]) + C[i] * .75


def frame(n):
    t = n / FPS
    if t < GROUP - 1e-6: f = group_frame(L, t)
    else:
        i = min(int((t - GROUP) / SHOT + 1e-6), 4); f = shot(i, t)
        for j in (i - 1, i + 1):                     # растворение по центру доли
            if 0 <= j < 5:
                d = (t - GROUP - max(i, j) * SHOT) / FADE + .5
                if 0 < d < 1:
                    k = d * d * (3 - 2 * d); k = k if j > i else 1 - k
                    f = f * (1 - k) + shot(j, t) * k
    return ((f + GRAIN[n // 2 % 8]) * 255).clip(0, 255).round().astype('u1')


if __name__ == '__main__':
    if '--still' in sys.argv:
        for t in sys.argv[2:]: cv2.imwrite(f'still_{t}.png', frame(int(float(t) * FPS)))
        sys.exit()
    N = round(DUR * FPS)
    if '--part' in sys.argv:                             # служебный режим: кусок кадров [a, b)
        a, b = map(int, sys.argv[2:4]); cv2.setNumThreads(1)
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
            '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-crf', '17', '-preset', 'veryfast', '-threads', '1',
            '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', sys.argv[4]], stdin=subprocess.PIPE)
        for n in range(a, b): p.stdin.write(frame(n).tobytes())
        p.stdin.close(); sys.exit(p.wait())
    out = sys.argv[1] if len(sys.argv) > 1 else 'heroes_edit.mp4'
    g = round(GROUP * FPS); cut = [0, g // 3, g * 2 // 3, g, N]   # групповой кадр тяжелее портретов
    ps = [subprocess.Popen([sys.executable, 'montage.py', '--part', str(a), str(b), f'part_{a}.mp4']) for a, b in zip(cut, cut[1:])]
    subprocess.run([sys.executable, 'sound.py'], check=True)
    assert not any([p.wait() for p in ps]), 'кусок не отрендерился'
    open('parts.txt', 'w').write(''.join(f"file 'part_{a}.mp4'\n" for a in cut[:-1]))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-i', 'parts.txt', '-i', 'sound.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k',
        '-movflags', '+faststart', out], check=True)
    for a in cut[:-1]: os.remove(f'part_{a}.mp4')
    os.remove('parts.txt')
