"""Мрачный бит 103.36 BPM, ре минор: 9 долей на групповой кадр, дальше по такту на портрет."""
import numpy as np, wave
SR = 48000; B = 60 / 103.36; N = int(29 * B * SR); rng = np.random.default_rng(7)
mix = np.zeros((N + SR * 4, 2)); wet = np.zeros_like(mix); duck = np.ones(len(mix))
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
T = lambda d: np.arange(int(d * SR)) / SR


def put(x, beat, g=1, pan=0, rv=0):
    i = max(0, int(beat * B * SR)); x = x[:len(mix) - i, None] * g * np.array([1 - max(pan, 0), 1 + min(pan, 0)])
    mix[i:i + len(x)] += x; wet[i:i + len(x)] += x * rv


def lp(x, fc):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(X / np.sqrt(1 + (f / fc) ** 6), len(x))


def bass(m, beats):
    t = T(beats * B + .08); f = hz(m) * (1 + .5 * np.exp(-t * 45)); ph = 2 * np.pi * np.cumsum(f) / SR
    e = np.minimum(t / .004, 1) * np.exp(-t * .9) * np.clip((t[-1] - t) / .08, 0, 1)
    return np.tanh(2.1 * np.sin(ph) + .35 * np.sin(2 * ph)) * e


def kick():
    t = T(.35); return np.tanh(2 * np.sin(2 * np.pi * (48 * t + 5 * (1 - np.exp(-t * 32))))) * np.exp(-t * 11)


def clap():
    t = T(.3); n = rng.normal(size=len(t)); n = lp(n, 4200) - lp(n, 800)
    return n * (np.exp(-t * 20) + sum(np.exp(-np.abs(t - d) * 500) for d in (.0, .011, .022)))


def hat():
    t = T(.06); n = rng.normal(size=len(t)); return (n - lp(n, 6500)) * np.exp(-t * 80)


def pluck(m):
    t = T(1.8); f = hz(m)
    return sum(np.sin(2 * np.pi * f * k * t * (1 + .0004 * k)) * np.exp(-t * (2.2 + 1.7 * k)) / k ** 1.3 for k in (1, 2, 3, 4, 6)) * np.minimum(t / .003, 1)


def pad(ms, beats):
    t = T(beats * B + .6); x = sum(np.sin(2 * np.pi * hz(m) * d * t + m) for m in ms for d in (.996, 1, 1.004))
    return x * np.minimum(t / .5, 1) * np.clip((t[-1] - t) / .6, 0, 1)


BASS = [(0, 38, .75), (1, 38, .5), (1.75, 38, .75), (2.5, 41, .75), (3.25, 36, .75)]
MEL = [(0, 74), (.75, 69), (1.5, 77), (2.25, 76), (3, 72)]
ROOT = [0, 0, -4, -2, 0, -4, 0]; CH = {0: (62, 65, 69), -4: (58, 62, 65), -2: (60, 64, 67)}
for bar in range(7):
    s = 1 + bar * 4; r = ROOT[bar]                    # затакт в одну долю, склейка попадает на 9-ю
    put(pad(CH[r], 4), s, .022, 0, .8)
    for b, m in MEL:
        put(pluck(m if r == 0 else m + (0 if m in (74, 77, 69) else -2)), s + b, .13, .3 * (-1) ** int(b * 4), .55)
    if bar >= 1:
        for b, m, d in BASS: put(bass(m + r, d), s + b, .42)
        put(clap(), s + 2, .3, 0, .35)
        for q in range(8): put(hat(), s + q / 2 + (.02 if q % 2 else 0), .10 if q % 2 else .06, .25)
    for b in ((0, 1.75, 2.5) if bar else (0, 2)):
        put(kick(), s + b, .6); i = int((s + b) * B * SR); n = int(.22 * SR); duck[i:i + n] *= np.linspace(.55, 1, n)
put(pluck(69), 0, .13, 0, .5); put(pluck(72), .5, .13, 0, .5)
t = T(2 * B); n = rng.normal(size=len(t)); put((n - lp(n, 1500)) * (t / t[-1]) ** 3, 7, .10, 0, .3)          # нарастание к склейке
t = T(2.2); put(np.sin(2 * np.pi * (34 * t + 9 * (1 - np.exp(-t * 9)))) * np.exp(-t * 2), 9, .45, 0, .2)       # удар на склейке
t = T(1.6); L = len(mix)
rev = np.stack([np.fft.irfft(np.fft.rfft(wet[:, c], 2 * L) * np.fft.rfft(lp(rng.normal(size=len(t)), 3500) * np.exp(-t * 3.6), 2 * L))[:L] for c in (0, 1)], 1)
x = (mix + rev * .03) ; x *= (.35 + .65 * duck)[:, None]; x = np.tanh(x[:N] * 1.25)
f = int(.25 * SR); x[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.5; x *= .84 / np.abs(x).max()
w = wave.open('sound.wav', 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes()); w.close()
