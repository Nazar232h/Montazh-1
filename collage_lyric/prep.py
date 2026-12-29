"""Чистит вырезки и собирает assets/. Запуск: python3 prep.py <папка cut> <папка src>"""
import sys, numpy as np, cv2, os
from scipy import ndimage as nd
from PIL import Image
C, S = sys.argv[1], sys.argv[2]; O = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets')
ld = lambda k: np.asarray(Image.open(f'{C}/{k}.png').convert('RGBA')).astype(np.float32)/255
src = lambda k: np.asarray(Image.open(f'{C}/{k}_src.png').convert('RGB')).astype(np.float32)/255
ss = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))
def biggest(a, n=1):
    l, c = nd.label(a > .35); 
    if c <= n: return a
    s = nd.sum(a > .35, l, range(1, c+1)); keep = np.argsort(s)[::-1][:n]+1
    m = nd.binary_dilation(np.isin(l, keep), iterations=2); return a*m
def bw(rgb, c=1.25, g=1.0, tint=(1, .97, .93)):
    y = rgb@np.array([.3, .59, .11]); lo, hi = np.percentile(y, 1), np.percentile(y, 99.3)
    y = np.clip((y-lo)/(hi-lo+1e-6), 0, 1)**g; y = np.clip((y-.5)*c+.5, 0, 1)
    return y[..., None]*np.array(tint)
def save(k, rgb, a, mx=1300):
    ys, xs = np.where(a > .05); p = 6
    y0, y1, x0, x1 = max(ys.min()-p, 0), ys.max()+p, max(xs.min()-p, 0), xs.max()+p
    im = np.dstack([rgb, a])[y0:y1, x0:x1]; im = Image.fromarray((np.clip(im, 0, 1)*255).astype(np.uint8))
    im.thumbnail((mx, mx), Image.LANCZOS); im.save(f'{O}/{k}.webp', quality=90); print(k, im.size)
def bwfg(k, a, **kw):
    s = src(k); m = a > .5; y = s@np.array([.3, .59, .11]); lo, hi = np.percentile(y[m], 1), np.percentile(y[m], 99.3)
    return bw(np.clip((s-lo)/(hi-lo), 0, 1), **kw)
for k, lo, hi, kw in [('youth', .35, .75, {}), ('lady', .35, .75, {}), ('mask1', .35, .75, {}), ('mask2', .35, .75, dict(g=.85)), ('hour', .4, .8, {}),
                      ('peony', .3, .7, dict(g=.75)), ('skel', .4, .8, dict(c=1.1)), ('heart', .4, .8, dict(c=1.1)), ('key', .6, .9, {}), ('watch', .4, .8, {})]:
    a = biggest(ss(lo, hi, ld(k)[..., 3])); save(k, bwfg(k, a, **kw), a)
for k in ['rose', 'mini', 'mini2', 'eye', 'credi', 'adamL', 'adamR', 'watch', 'heart']:   # цветные
    a = biggest(ss(.3, .7, ld(k)[..., 3]))
    if k in ('adamL', 'adamR', 'credi'): a = np.maximum(a, nd.binary_erosion(nd.binary_fill_holes(nd.binary_closing(a > .3, iterations=9)), iterations=2))
    save(k+'_c', np.clip(src(k)**.9*1.06, 0, 1), a)
# Икар: пересечение двух масок, вторая считается порогом с заполнением дыр
i = ld('icarus')[..., 3]; j = np.asarray(Image.open(f'{C}/icarus_isnet.png'))[..., 3]/255.
m = nd.binary_fill_holes(nd.binary_closing(j > .55, iterations=6)); m = nd.gaussian_filter(m.astype(float), 1.5)
a = biggest(ss(.4, .7, np.minimum(ss(.4, .8, i), m))); save('icarus', bwfg('icarus', a, c=1.1), a)
a = ss(.4, .8, ld('justice')[..., 3]); h, w = a.shape; yy, xx = np.mgrid[:h, :w]/np.array([h, w]).reshape(2, 1, 1)
top = np.interp(xx[0], [.15, .185, .21, .25, .29, .34, .36, .365, .4, .45, .5, .53, .55, .57, .6, .61], [.3, .19, .135, .105, .096, .1, .12, .135, .128, .133, .155, .185, .22, .25, .29, 0])
a = a*((yy > top) | (xx < .15))*~((yy > .613) & (xx > .63+(yy-.615)*1.2)); a = biggest(a); save('justice', bwfg('justice', a, c=1.1), a)
# облака: «теплота» против синевы неба
def cloud(k, f, box, lo, hi, g):
    s = np.asarray(Image.open(f'{S}/{f}').convert('RGB')).astype(np.float32)/255; h, w = s.shape[:2]
    s = s[int(box[1]*h):int(box[3]*h), int(box[0]*w):int(box[2]*w)]; b = cv2.GaussianBlur(s, (0, 0), 5)
    H, W = b.shape[:2]; y, x = np.mgrid[:H, :W]; n = sum(nd.zoom(np.random.default_rng(3+q).random((q, q*2)), (H/q, W/q/2), order=3)[:H, :W]*r for q, r in ((4, .3), (9, .2), (20, .12)))
    e = 1.18-np.hypot((x/W-.5)/.5, (y/H-.56)/.5)-n+.05                       # округлый силуэт, чтобы не было прямых краёв
    a = np.minimum(ss(lo, hi, b[..., 0]-b[..., 2]), ss(0, .05, e)); a = biggest(nd.gaussian_filter(nd.binary_fill_holes(nd.binary_opening(a > .5, iterations=6)).astype(float), 1.6))
    s = s*.86+.14*np.array([.98, .9, .93]); m = a > .5; L = np.percentile(s[m]@np.array([.3, .59, .11]), 98); save(k, np.clip((s/L)**g*1.02, 0, 1)*np.array([1, .985, .97]), a, 1500)
cloud('cloud1', 'met438642.png', (.08, .4, .82, .86), -.04, .04, .6)
cloud('cloud2', 'met437549.png', (.3, .12, .95, .56), -.05, .03, .55)
def flat(k, f, box, mx, fn=lambda x: x):
    im = Image.open(f'{S}/{f}').convert('RGB'); w, h = im.size; im = im.crop((int(box[0]*w), int(box[1]*h), int(box[2]*w), int(box[3]*h))); im.thumbnail((mx, mx))
    Image.fromarray((np.clip(fn(np.asarray(im)/255.), 0, 1)*255).astype(np.uint8)).save(f'{O}/{k}.webp', quality=88); print(k, im.size)
flat('maze', 'wV0049739.png', (.055, .04, .94, .73), 2200, lambda x: bw(x, 1.2, .8))
flat('sky', 'met438642.png', (.03, .02, .97, .9), 1900, lambda x: np.clip(x**.8*1.08, 0, 1))
flat('candle', 'met436839.png', (.61, .19, .855, .52), 1500)
flat('magd', 'met436839.png', (.12, .06, .68, .5), 900)
