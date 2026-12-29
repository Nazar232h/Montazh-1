"""Все SFX синтезированы здесь. python3 sound.py MUSIC OUT.wav"""
import sys, subprocess, numpy as np, scipy.signal as g
from scipy.io import wavfile
SR = 48000; DUR = 19.0; L = int(SR*DUR); R = np.random.default_rng(5)
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', sys.argv[1], '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
m = np.frombuffer(raw, np.float32).reshape(-1, 2)[:L]; m = np.pad(m, ((0, L-len(m)), (0, 0))).copy()
fx = np.zeros((L+SR*3, 2)); duck = np.ones(L)
T = lambda d: np.arange(int(SR*d))/SR
def bp(x, a, b, o=2): return g.sosfilt(g.butter(o, [a, b], 'band', fs=SR, output='sos'), x)
def lp(x, a, o=2): return g.sosfilt(g.butter(o, a, fs=SR, output='sos'), x)
def hp(x, a, o=2): return g.sosfilt(g.butter(o, a, 'high', fs=SR, output='sos'), x)
nz = lambda d: R.normal(0, 1, int(SR*d))
def nrm(x): return x/(np.abs(x).max()+1e-9)
def add(t, x, v=.3, p0=0., p1=None):
    p1 = p0 if p1 is None else p1; x = nrm(x)*v; k = min(400, len(x)//4); x[-k:] *= np.linspace(1, 0, k)
    p = np.linspace(p0, p1, len(x)); i = max(0, int(t*SR)); x = x[:len(fx)-i]; p = p[:len(x)]
    fx[i:i+len(x), 0] += x*np.cos((p+1)*np.pi/4); fx[i:i+len(x), 1] += x*np.sin((p+1)*np.pi/4)
def sweep(d, f0, f1, q=1.2, pk=.6):  # шум через движущийся фильтр
    n = nz(d); u = np.linspace(0, 1, len(n)); o = np.zeros(len(n)); K = 14
    for k in range(K):
        c = f0*(f1/f0)**(k/(K-1)); w = np.clip(1-np.abs(u*(K-1)-k), 0, 1); o += bp(n, c/q, min(c*q, 20000))*w/np.sqrt(c)
    return o*np.where(u < pk, (u/pk)**2, ((1-u)/(1-pk))**1.5)
def whoosh(t, d=.4, v=.3, up=True, p=(-.8, .8)): add(t-d*.6, sweep(d, 300 if up else 5000, 5000 if up else 300, 1.5), v, *p)
def boom(t, v=.5, f=52, d=.9):
    x = T(d); add(t, np.sin(2*np.pi*(f*x + 9*(1-np.exp(-x*22))/3))*np.exp(-x*4.5) + .25*lp(nz(d), 900)*np.exp(-x*35), v); dk(t, .35, .3)
def dk(t, d, a):
    i = int(t*SR); n = int(d*SR); duck[i:i+n] = np.minimum(duck[i:i+n], 1-a*np.linspace(1, 0, n)[:len(duck[i:i+n])])
def shutter(t, v=.28, p=0.):
    x = np.zeros(int(.16*SR))
    for o, a, f in ((0, 1, 3200), (.012, .5, 5200), (.062, .9, 2400), (.075, .4, 6500)):
        n = nz(.03)*np.exp(-T(.03)*190); i = int(o*SR); x[i:i+len(n)] += nrm(bp(n, f*.6, f*1.6))*a
    add(t, x, v, p)
def click(t, v=.1, p=0.):
    x = T(.05); f = R.uniform(1500, 2600); add(t, bp(nz(.05), 1200, 7000)*np.exp(-x*140) + .5*np.sin(2*np.pi*f*x)*np.exp(-x*110), v, p)
def pencil(t, d, v=.1, p=0.):
    x = T(d); add(t, bp(nz(d), 2500, 8500)*(.15+np.abs(np.sin(2*np.pi*7.5*x))**1.5)*np.minimum(1, np.minimum(x*30, (d-x)*20)), v, p)
def glitch(t, v=.15, d=.12):
    o = []
    for _ in range(6):
        n = int(SR*d/6); f = R.choice([90, 220, 700, 1800, 4200]); o.append(np.sign(np.sin(2*np.pi*f*np.arange(n)/SR))*R.uniform(.2, 1) if R.random() < .6 else R.normal(0, .5, n))
    add(t, lp(np.concatenate(o), 7000), v, -.4, .4)
def slap(t, p):  # полароид падает на стол
    x = T(.14); add(t, lp(nz(.14), 1600)*np.exp(-x*45) + .7*np.sin(2*np.pi*150*x)*np.exp(-x*40), .34, p); shutter(t-.05, .22, p)
def heartb(t, v=.4):
    for o, a in ((0, 1), (.17, .7)): x = T(.22); add(t+o, np.sin(2*np.pi*(48*x+1.5*(1-np.exp(-x*40))))*np.exp(-x*17), v*a)
# включение кинескопа
x = T(.5); add(.02, np.sin(2*np.pi*(60*x+500*x**2))*np.exp(-x*9) + .5*hp(nz(.5), 3000)*np.exp(-x*16), .3); boom(.12, .38, 45)
x = T(1.6); add(.05, np.sin(2*np.pi*(15000-1500*np.exp(-x*8))*x)*np.exp(-x*3), .012)
# A
for t, p in ((.62, .2), (1.28, -.5), (1.81, -.2), (2.5, .3)): click(t, .12, p)
for i in range(3): whoosh(1.10+i*.07, .3, .2, i % 2 == 0, (i-1, i-1))
boom(1.04, .3); whoosh(2.02, .45, .34); boom(2.05, .42); glitch(2.02)
n = nz(1.1); u = np.linspace(0, np.pi, len(n)); add(2.0, bp(n, 350, 1100)*np.sin(u)*(1+.4*np.sin(u*7)), .13, -.7, .7)   # метель
for i, t in enumerate((3.0, 3.24, 3.5, 3.76)): shutter(t, .34, (-.5, .5, -.3, .3)[i]); whoosh(t, .18, .16, i % 2 == 0); glitch(t, .09, .07)
add(3.4, sweep(.62, 400, 9000, 1.4, .97), .3)
# B
boom(4.03, .55, 40, 1.4); duck[int(4.03*SR):int(4.5*SR)] *= 1
for t, p in ((4.27, .2), (4.68, -.2), (5.15, .5)): click(t, .13, p)
whoosh(5.2, .5, .22); x = T(.6); add(5.12, sum(np.sin(2*np.pi*f*x) for f in (62, 93, 94.5))*np.sin(np.pi*x/.6), .22)
whoosh(5.72, .16, .22, False, (0, 0)); boom(5.78, .3, 44, .6); click(5.84, .12, -.5)
heartb(6.13, .5); heartb(6.76, .5); whoosh(6.66, .3, .13); click(7.13, .07); 
# C
add(7.05, sweep(.55, 300, 8000, 1.5, .9), .28, -.5, .2)
x = T(1.2); add(7.55, sum(np.sin(2*np.pi*f*x)*np.exp(-x*(4+i)) for i, f in enumerate((1318, 1976, 2637, 3951))), .1)  # звон
whoosh(7.8, .22, .15, True, (0, 0)); [pencil(t, d, .13, -.3+i*.1) for i, (t, d) in enumerate(((7.75, .25), (8.06, .2), (8.36, .16), (8.57, .22), (8.87, .24)))]
pencil(9.13, .32, .22, .1)
slap(9.47, -.7); slap(9.85, .6); slap(10.31, -.6); slap(10.54, 0); slap(10.8, .6)
whoosh(11.32, .75, .42, True, (-.9, .9)); pencil(11.24, .25, .12, .1); boom(11.52, .32); pencil(11.8, .32, .22, .6)
x = T(.12); [add(t, np.sin(2*np.pi*(420*x+1700*x*x))*np.exp(-x*22), .15, p) for t, p in ((11.66, -.6), (11.96, .7))]
# D
glitch(12.66, .2, .1); boom(12.7, .55, 38, 1.5); click(13.1, .1); heartb(13.44, .32)
add(13.3, sweep(1.14, 200, 8000, 1.4, .97), .34, -.3, .3); boom(14.42, .75, 46, 1.5)
x = T(1.6); add(14.42, lp(nz(1.6), 2600)*np.exp(-x*3.2), .2)
for k in range(22): # пузыри
    t = 14.6+R.random()*3; f = R.uniform(350, 1100); x = T(.07); add(t, np.sin(2*np.pi*(f*x+f*6*x*x))*np.sin(np.pi*x/.07), R.uniform(.02, .06), R.uniform(-.8, .8))
click(15.1, .1, -.3); click(15.6, .1, .3); [click(t, .13, .4) for t in (16.14, 16.35, 16.83)]
t = 15.62
while t < 17.7: click(t, .05 + .03*(t-15.6), (-1)**int(t*24)*.7); t += .058 if t < 17 else .036   # плёнка стрекочет
whoosh(15.75, .5, .2, True, (0, 0)); add(17.0, sweep(.78, 400, 9500, 1.4, .97), .36)
for i in range(5): shutter(17.78+i*.1, .3, (-1)**i*.5)
boom(18.25, .5)
x = T(.5); add(18.6, np.sin(2*np.pi*(2600*x-2500*x*x))*np.exp(-x*11)+.6*hp(nz(.5), 2500)*np.exp(-x*20), .3); add(18.62, np.sin(2*np.pi*55*x)*np.exp(-x*12), .4)
# мастер: музыка + SFX, мягкий лимитер
m *= duck[:, None]; m[int(18.62*SR):] *= np.linspace(1, 0, L-int(18.62*SR))[:, None]**2
mr = np.sqrt((m**2).mean()); m *= .15/mr
y = m + fx[:L]*.85; y = np.tanh(y*1.05)
y *= .89/np.abs(g.resample_poly(y, 4, 1, axis=0)).max()
print('music rms', np.sqrt((m**2).mean()), 'sfx rms', np.sqrt((fx[:L]**2).mean()))
wavfile.write(sys.argv[2], SR, (y*32767).astype(np.int16))
