"""Звук: хук (приглушённая песня, удары, нарастание, пауза) + чистая песня из записи экрана. → WORK/au/final.wav"""
import os, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
A = os.environ['WORK']+'/au/'; sr = 44100; HOOK, DUR, OFF = 3.0, 42.5, .2883      # запись начинается на 0.2883 c шкалы ролика
song = wavfile.read(A+'rec.wav')[1].astype(float)/32768; old = wavfile.read(A+'verse.wav')[1].astype(float)/32768
N = int(DUR*sr); out = np.zeros((N, 2)); at = lambda t: int(round((t+HOOK)*sr)); rng = np.random.default_rng(1)
def add(t, x, g=1.):
    x = np.repeat(x[:, None], 2, 1) if x.ndim == 1 else x; a = at(t); x = x[:N-a]; out[a:a+len(x)] += x*g
tt = lambda d: np.arange(int(d*sr))/sr; f = lambda o, c, k: butter(o, c, k, fs=sr, output='sos')
def boom(d=.9, f0=150, f1=42, k=5): t = tt(d); return np.sin(2*np.pi*(f1*t+(f0-f1)/18*(1-np.exp(-18*t))))*np.exp(-k*t)+sosfilt(f(2, 2500, 'low'), rng.normal(0, 1, len(t)))*np.exp(-45*t)*.5
def swish(d=.09): t = tt(d); return sosfilt(f(2, [1500, 7000], 'band'), rng.normal(0, 1, len(t)))*np.sin(np.pi*t/d)**2
# песня: первые 0.29 c (их нет в записи) — из съёмочного звука, под ударом
s = song.copy(); x = int(.05*sr); s[:x] *= np.linspace(0, 1, x)[:, None]; add(OFF, s)
h = old[:int((OFF+.05)*sr)]*(song[:sr].std()/old[:sr].std())*.8; h[-x:] *= np.linspace(1, 0, x); add(0, h)
# хук: та же песня «из-за стены», фильтр открывается
q = song[int((1.-OFF)*sr):int((3.7-OFF)*sr)]; u = np.linspace(0, 1, len(q))[:, None]**2
q = sosfilt(f(4, 180, 'low'), q, axis=0)*(1-u)*1.5+sosfilt(f(2, 900, 'low'), q, axis=0)*u; e = np.ones(len(q)); e[-900:] = np.linspace(1, 0, 900); e[:900] = np.linspace(0, 1, 900); add(-3, q*e[:, None], .9)
for t, g in ((-3, .55), (-2.5, .5), (-2, .65), (-1.5, .5)): add(t, boom()[:int(1.1*sr) if t < -1.5 else None], g)
from_ = [-1.25, -1., -.875, -.75, -.667, -.583, -.5, -.433, -.367]
for i, t in enumerate(from_): add(t-.03, swish(), .25+.03*i)
t = tt(1.2); r = sosfilt(f(2, [900, 9000], 'band'), rng.normal(0, 1, len(t)))*.16+np.sin(2*np.pi*(110*t+150*t**2))*.10; r *= (t/1.2)**2.2; r[-400:] *= np.linspace(1, 0, 400); add(-1.5, r)
out[at(-.3):at(0)] *= .0; add(0, boom(1.3, 190, 38, 3.2), .6)
k = int(.35*sr); out[-k:] *= np.cos(np.linspace(0, np.pi/2, k))[:, None]
out = np.where(np.abs(out) > .7, np.sign(out)*(.7+.25*np.tanh((np.abs(out)-.7)/.25)), out)        # мягкий потолок −0.4 dB
wavfile.write(A+'final.wav', sr, (out*32767).astype(np.int16))
