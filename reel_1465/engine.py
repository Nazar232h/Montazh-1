"""Маленький композитор: текст-слои, вырезки, хроника, моушн-блюр. 1440x1080, 30 fps."""
import os, glob, functools, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
cv2.setNumThreads(1)
W, H, FPS = 1440, 1080, 30
WORK = os.environ['WORK']                       # папка с кадрами, фото, шрифтами
RED, YEL, WHT, BLK = (236, 12, 34), (240, 226, 20), (245, 245, 242), (14, 12, 13)
FONT = dict(cond=('osw.ttf', 700), black=('inter.ttf', 900), blacki=('interi.ttf', 900),
            drip=('wet.ttf', None), fat=('rubik.ttf', 900), mid=('inter.ttf', 650), dirt=('dirt.ttf', None))

@functools.lru_cache(64)
def font(name, size):
    f, wg = FONT[name]; F = ImageFont.truetype(f'{WORK}/fonts/{f}', size)
    if wg: F.set_variation_by_axes([wg])
    return F

def prem(a):                                     # RGBA -> BGRA премультиплай
    a = np.asarray(a).astype(np.float32); al = a[..., 3:4] / 255
    return np.dstack([a[..., 2::-1] * al, a[..., 3]]).round().astype(np.uint8)

@functools.lru_cache(400)
def text(s, fnt='cond', color=YEL, w=None, h=None, skew=0., stroke=0, scol=BLK, ext=0, tab=None, outline=0, shadow=False):
    """Глифы вписываются точно в w x h (отсюда «вытянутая» типографика)."""
    F = font(fnt, 300); b = F.getbbox(s); tw, th = b[2]-b[0], b[3]-b[1]
    m = Image.new('L', (tw+8, th+8), 0); ImageDraw.Draw(m).text((4-b[0], 4-b[1]), s, font=F, fill=255)
    if w is None and h is None: h = 200
    w = w or round(tw*h/th); h = h or round(th*w/tw)
    m = np.array(m.resize((int(w), int(h)), Image.LANCZOS))
    pad = 24 + stroke + outline + ext*4 + int(abs(skew)*h)
    m = cv2.copyMakeBorder(m, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=0)
    if skew: m = cv2.warpAffine(m, np.float32([[1, -skew, skew*m.shape[0]/2], [0, 1, 0]]), m.shape[::-1], flags=cv2.INTER_LINEAR)
    out = np.zeros((*m.shape, 4), np.float32)
    def over(mask, col):
        a = mask.astype(np.float32)[..., None]/255
        out[..., :3] = out[..., :3]*(1-a) + np.array(col[::-1], np.float32)*a; out[..., 3:] = out[..., 3:]*(1-a) + 255*a
    k = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*r+1, 2*r+1))
    if tab:
        t = np.zeros_like(m); p = pad; cv2.rectangle(t, (p-20, p-16), (m.shape[1]-p+20, m.shape[0]-p+16), 255, -1)
        over(t, tab)
    if shadow: over((cv2.GaussianBlur(np.roll(m, (8, 8), (0, 1)), (0, 0), 12)*.8).astype(np.uint8), (0, 0, 0))
    for i in range(ext, 0, -1):                 # контурные «эхо»-копии как в референсе
        s_ = np.roll(m, (i*9, i*5), (0, 1)); e = cv2.subtract(cv2.dilate(s_, k(1)), cv2.erode(s_, k(1)))
        over(s_, BLK); over(e, color)
    if stroke: over(cv2.dilate(m, k(stroke)), scol)
    if outline: out[:] = 0; over(cv2.subtract(cv2.dilate(m, k(outline)), m), color)
    else: over(m, color)
    return out.round().astype(np.uint8)

def put(cv, L, x, y, s=1., r=0., a=1., sx=1.):
    """Вклеить слой центром в (x,y)."""
    if a <= 0 or s <= 0.003: return
    h, w = L.shape[:2]; c, n = math.cos(math.radians(r)), math.sin(math.radians(r))
    A = np.float32([[c*s*sx, -n*s, 0], [n*s*sx, c*s, 0]]); A[:, 2] = (x, y) - A[:, :2] @ (w/2, h/2)
    q = A[:, :2] @ np.float32([[0, w, 0, w], [0, 0, h, h]]) + A[:, 2:]
    x0, y0 = max(0, int(q[0].min())-1), max(0, int(q[1].min())-1); x1, y1 = min(W, int(q[0].max())+2), min(H, int(q[1].max())+2)
    if x1 <= x0 or y1 <= y0: return
    A[:, 2] -= (x0, y0)
    o = cv2.warpAffine(L, A, (x1-x0, y1-y0), flags=cv2.INTER_AREA if s < .6 else cv2.INTER_LINEAR).astype(np.float32)*a
    R = cv[y0:y1, x0:x1]; R *= 1-o[..., 3:]/255; R += o[..., :3]

ease = lambda p: 1-2**(-10*min(max(p, 0), 1)) if p < 1 else 1.
def back(p): p = min(max(p, 0), 1)-1; return 1+2.4*p**3+1.4*p**2

def anim(cv, L, t, t0, x, y, kind='slam', dur=.22, r=0., s=1., drift=.03, t1=None, a=1.):
    """Появление слоя в t0 с моушн-блюром, медленный наезд, уход в t1."""
    if t < t0-1e-6 or (t1 and t > t1+.14): return
    def st(u):
        p = (u-t0)/dur; e = ease(p); dx = dy = 0; z = 1; al = 1
        if kind == 'slam': z = 1+1.5*(1-e); al = min(1, .35+max(p, 0)*3)
        elif kind == 'pop': z = max(.01, back(p))
        elif kind == 'left': dx = -W*1.1*(1-e)
        elif kind == 'right': dx = W*1.1*(1-e)
        elif kind == 'up': dy = H*1.0*(1-e)
        elif kind == 'down': dy = -H*1.0*(1-e)
        z *= 1+drift*max(0, u-t0)
        if t1 and u > t1: dx += W*1.3*((u-t1)/.14)**2
        return x+dx, y+dy, s*z, al
    A, B = st(t), st(t+.6/FPS)
    d = abs(A[0]-B[0])+abs(A[1]-B[1])+abs(A[2]-B[2])*600
    n = 1 if d < 10 else min(9, 3+int(d/25))
    if n == 1: put(cv, L, *A[:3], r, A[3]*a); return
    acc = np.zeros_like(cv)
    for i in range(n):
        c = cv.copy(); q = st(t+.6/FPS*i/(n-1)); put(c, L, *q[:3], r, q[3]*a); acc += c
    cv[:] = acc/n

@functools.lru_cache(24)
def _jpg(f): return cv2.imread(f)
@functools.lru_cache(40)
def _n(name): return sorted(glob.glob(f'{WORK}/ft/{name}_*.jpg'))
def foot(cv, name, u, tint=None, dark=.55, z=1.04, con=1.15):
    """Кадр хроники name в момент u секунд: контраст, затемнение, тонировка (дуотон)."""
    fs = _n(name); im = _jpg(fs[min(len(fs)-1, max(0, int(u*FPS)))]).astype(np.float32)
    im = cv2.warpAffine(im, np.float32([[z, 0, W/2*(1-z)], [0, z, H/2*(1-z)]]), (W, H))
    if tint is not None:
        g = np.clip((im.mean(2, keepdims=True)-118)*con+118, 0, 255)/255; im = g**1.15*np.array(tint[::-1], np.float32)
    else: im = np.clip((im-110)*con+110, 0, 255)
    cv[:] = im*dark

@functools.lru_cache(120)
def singer(c, i, rim=None, mono=False):
    """Вырезанный из фона кадр съёмки + контур-«стикер»."""
    fs = _seg(c); im = cv2.imread(fs[min(len(fs)-1, max(0, i))], -1); al = im[..., 3]
    al = cv2.GaussianBlur(cv2.erode(al, np.ones((3, 3), np.uint8)), (0, 0), 1.3)
    f = im[..., :3].astype(np.float32); f = np.clip((f-88)*1.28+100, 0, 255)
    if mono: f = np.repeat(f @ np.float32([.25, .5, .25])[:, None], 3, 2)
    a = al[..., None].astype(np.float32)/255; o = np.dstack([f*a, al])
    if rim:
        k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (19, 19))
        m = cv2.GaussianBlur(cv2.dilate((al > 120).astype(np.uint8)*255, k), (0, 0), 1)[..., None].astype(np.float32)/255
        u = np.dstack([m*np.float32(rim[::-1]), m*255]); o = o+u*(1-a)
    return np.clip(o, 0, 255).astype(np.uint8)
@functools.lru_cache(20)
def _seg(c): return sorted(glob.glob(f'{WORK}/seg/{c}_*.png'))

# ---- фото ----
EYE = {  # линия глаз (доли кадра) и ширина лица — чтобы лица совпадали при быстрой смене
 'ablai': (0.567, 0.356, 0.24), 'abulkhair': (.50, .325, .23), 'baitursyn2': (0.351, 0.45, 0.46), 'farabi': (.62, .38, .15), 'farabi2': (.68, .40, .13),
 'janibek': (0.484, 0.294, 0.3), 'kabanbay1': (0.494, 0.346, 0.36), 'karasai3': (0.602, 0.267, 0.16), 'kashgari': (.47, .215, .23), 'kasym': (0.508, 0.392, 0.46),
 'kenesary': (0.563, 0.242, 0.28), 'kerei': (0.49, 0.348, 0.26), 'margulan2': (0.405, 0.388, 0.42), 'raiymbek': (0.469, 0.391, 0.36), 'satpaev': (0.43, 0.347, 0.3),
 'shokan': (0.622, 0.286, 0.22), 'bogenbai2': (0.533, 0.453, 0.22), 'nauryzbai': (.47, .175, .26), 'ryskulbek': (.49, .37, .52), 'asanova': (.62, .32, .48),
 'sypataev': (.35, .20, .22), 'u_farabi': (.41, .365, .55), 'u_kashgari': (.24, .53, .50), 'u_dulati1': (.60, .40, .40), 'u_dulati2': (.66, .455, .42),
 'tauke2': (.45, .30, .40), 'kasym2': (.45, .42, .15)}
UP = '/root/.claude/uploads/301fa703-ea83-528a-8d34-628d58fe83dc/'
USER = {'u_farabi': '0f97b720-image.jpg', 'u_kashgari': 'a17cd554-image.jpg', 'u_dulati1': '93a18534-image.jpg', 'u_dulati2': '1d588ddf-image.jpg'}
@functools.lru_cache(60)
def photo(n):
    im = np.array(Image.open(UP+USER[n] if n in USER else f'{WORK}/img/p/{n}.img').convert('RGB'))[..., ::-1].copy()
    return cv2.GaussianBlur(im, (0, 0), 5.5) if n == 'nauryzbai' else im   # исходник «пиксельный»
@functools.lru_cache(80)
def face(n, mono=.0, fw=.27, ey=.42, w=W, h=H):
    """Фото на весь кадр: глаза всегда в (0.5, ey), лицо всегда fw ширины."""
    im = photo(n); ih, iw = im.shape[:2]; x, y, f = EYE[n]; s = fw*w/(f*iw)
    M = np.float32([[s, 0, w/2-x*iw*s], [0, s, ey*h-y*ih*s]])
    bg = cv2.resize(im, (w, h)); bg = cv2.GaussianBlur(bg, (0, 0), 60)*.3
    fg = cv2.warpAffine(im, M, (w, h), flags=cv2.INTER_CUBIC if s > 1 else cv2.INTER_AREA)
    m = cv2.warpAffine(np.full((ih, iw), 255, np.uint8), M, (w, h)); m = cv2.copyMakeBorder(m, 200, 200, 200, 200, cv2.BORDER_REPLICATE); m = cv2.GaussianBlur(cv2.erode(m, np.ones((int(.15*w)|1, int(.15*w)|1), np.uint8)), (0, 0), .035*w)[200:-200, 200:-200]
    a = (m/255.)[..., None]; o = fg*a+bg*(1-a)   # края фото растворяются в фоне
    if s > 2: o = cv2.addWeighted(o.astype(np.float32), 1.5, cv2.GaussianBlur(o.astype(np.float32), (0, 0), 3), -.5, 0)
    g = (o @ np.float64([.15, .55, .3]))[..., None]; o = o*(1-mono)+g*mono
    return np.clip((o-120)*1.12+112, 0, 255).astype(np.float32)
@functools.lru_cache(40)
def cutout(n, rim=RED, mono=True, hh=900):
    """Вырезка из фото (маска rembg) с контуром."""
    im = cv2.imread(f'{WORK}/cut/{n}.png', -1); s = hh/im.shape[0]; im = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
    im = cv2.copyMakeBorder(im, 30, 0, 30, 30, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))
    al = im[..., 3]; f = im[..., :3].astype(np.float32)
    if mono: f = np.repeat(np.clip((f.mean(2, keepdims=True)-115)*1.2+120, 0, 255), 3, 2)
    a = al[..., None].astype(np.float32)/255; o = np.dstack([f*a, al])
    if rim:
        k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (17, 17)); m = cv2.GaussianBlur(cv2.dilate((al > 128).astype(np.uint8)*255, k), (0, 0), 1)[..., None]/255.
        o = o+np.dstack([m*np.float32(rim[::-1]), m*255])*(1-a)
    return np.clip(o, 0, 255).astype(np.uint8)
@functools.lru_cache(40)
def card(n, w, h, border=YEL, mono=1., fw=.30, ey=.42, b=5):
    im = face(n, mono, fw, ey, w, h).astype(np.uint8).copy() if n in EYE else cv2.resize(photo(n), (w, h), interpolation=cv2.INTER_AREA)
    if b: cv2.rectangle(im, (0, 0), (w-1, h-1), border[::-1], b*2)
    return np.dstack([im, np.full((h, w), 255, np.uint8)])

_rng = np.random.default_rng(3)
GR = [cv2.GaussianBlur(_rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), .8)[..., None]*9 for _ in range(6)]
yy, xx = np.mgrid[0:H, 0:W]; VIG = (1-.33*(((xx-W/2)/(W/2))**2+((yy-H/2)/(H/2))**2)/2)[..., None].astype(np.float32)
def finish(cv, i, shake=0., split=0, flash=None):
    if shake:
        r = np.random.default_rng(i); dx, dy = r.normal(0, shake, 2); z = 1+shake/500
        cv = cv2.warpAffine(cv, np.float32([[z, 0, W/2*(1-z)+dx], [0, z, H/2*(1-z)+dy]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
    if split: cv = np.dstack([np.roll(cv[..., 0], split, 1), cv[..., 1], np.roll(cv[..., 2], -split, 1)])
    cv = cv*VIG+GR[i % 6]+3; cv[::4] *= .965
    if flash is not None: cv = cv*(1-flash[1])+np.float32(flash[0][::-1])*flash[1]
    return np.clip(cv, 0, 255).astype(np.uint8)
