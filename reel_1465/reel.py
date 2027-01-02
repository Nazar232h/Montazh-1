"""Сцены ролика «1465». t=0 — начало песни (перед ним хук −3…0), куплет с t=5; доли бита ровно каждые 0.5 с (120 BPM)."""
import sys, subprocess, json, functools
from typo import *
from typo import _script
HOOK, DUR = 3.0, 42.5      # хук идёт в t = −3…0, ролик длится HOOK + 39.5 с
S0 = {'c0': 4.55, 'c1': 7.09, 'c2': 8.88, 'c3': 14.89, 'c5': 20.89, 'c6': 25.87, 'c7': 32.98}   # начало каждого клипа
idx = lambda c, t: int(round((t-S0[c])*FPS))
def grad(cv, y0=.55, k=.85): cv *= 1-k*np.clip((yy/H-y0)/(1-y0), 0, 1)[..., None].astype(np.float32)
def side(cv, left=True, k=.8): cv *= 1-k*np.clip(1-xx/W*1.5 if left else xx/W*1.5-.5, 0, 1)[..., None].astype(np.float32)
def small(cv, s, x, y, h=17, a=.8): put(cv, text(s, 'mid', WHT, h=h), x, y, a=a)
def ui(cv): small(cv, 'KALIFARNIYA', 130, 52); small(cv, '1465', W-90, 52)
def zoom(cv, z, y=.42): cv[:] = cv2.warpAffine(cv, np.float32([[z, 0, W/2*(1-z)], [0, z, y*H*(1-z)]]), (W, H), borderMode=cv2.BORDER_REPLICATE)

# 0–5 c: батыры, ханы, учёные. Глаза всегда в одной точке, смена каждые 0.25 с
PPL = [('ablai', 'АБЫЛАЙ', 'хан'), ('kabanbay1', 'ҚАБАНБАЙ', 'батыр'), ('kenesary', 'КЕНЕСАРЫ', 'хан'), ('bogenbai2', 'БӨГЕНБАЙ', 'батыр'), ('abulkhair', 'ӘБІЛҚАЙЫР', 'хан'),
       ('nauryzbai', 'НАУРЫЗБАЙ', 'батыр'), ('kasym', 'ҚАСЫМ', 'хан'), ('raiymbek', 'РАЙЫМБЕК', 'батыр'), ('tauke2', 'ТӘУКЕ', 'хан'), ('karasai3', 'ҚАРАСАЙ', 'батыр'), (None, 'ЖӘҢГІР', 'хан'),
       ('u_farabi', 'ӘЛ-ФАРАБИ', 'ойшыл'), ('shokan', 'УӘЛИХАНОВ', 'Шоқан'), ('satpaev', 'СӘТБАЕВ', 'Қаныш'), ('baitursyn2', 'БАЙТҰРСЫНҰЛЫ', 'Ахмет'), ('margulan2', 'МАРҒҰЛАН', 'Әлкей')]
def intro(cv, t):
    k = int(t/.25+1e-4)
    if k < 16:
        n, nm, sc = PPL[k]; u = t-k*.25
        if n: cv[:] = face(n, mono=(.55, 1., .8)[k % 3]); zoom(cv, 1.07-.07*ease(u/.25))
        else: foot(cv, 'cavB', .5+u, None, .85)
        grad(cv, .48, .92); w = min(1120, aspect(nm, .05)*185)
        lock(cv, t+.06, ('p', k), (Wd(nm, k*.25),), W/2, 880, w, cool=1.5, push=0); put(cv, _script(sc, 105, (255, 44, 56)), W/2+w/2-60, 985, r=-6)
    else:
        foot(cv, 'cavA', t-4+.4, None, .3); lock(cv, t, 'y0', (Wd('1465', 4.0, 'g', .06),), W/2, 480, 1100, maxh=560)
        script(cv, t, 4.04, 'Қазақ хандығы', W/2+220, 860, 150, dur=.16); ui(cv)

def crowd(c, t, names, t0):   # предки поднимаются за спиной
    foot(c, 'cavC', t-t0+.1, None, .3); c[:] = cv2.GaussianBlur(c, (0, 0), 4)
    for i, (n, x, h) in enumerate(names): e = ease((t-t0-i*.1)/.3); put(c, cutout(n, None, True, h), x, H-h/2+60+(1-e)*420, 1+.05*(t-t0), a=.85*min(1, e*1.4))
def s0(cv, t):   # Жау келгенде раз на раз да ата-баба — один дубль: голова поднимается ровно к слову «Жау»
    i = idx('c0', t)
    if t < 5.75:
        def back(c): foot(c, 'cavA', .2+t-4.5, None, .2+.3*ease((t-4.9)/.2), z=1.04+.1*(t-4.5)); c[:] = cv2.GaussianBlur(c, (0, 0), 3); ghost(c, t, 4.95, 'ЖАУ', 400, 700, a=.9, track=.08)
        sing(cv, 'c0', i, back, z=1.42+.16*(t-4.5)+.1*ease((t-4.95)/.15)*(t >= 4.95), dx=-60); cv *= .55+.45*ease((t-4.5)/.5); grad(cv, .58)
        lock(cv, t, 's0a', ([Wd('ЖАУ', 4.95, 'r'), Wd('КЕЛГЕНДЕ', 5.21)],), W/2, 905, 980, tilt=(8, 0, 0))
    elif t < 6.24: sing(cv, 'c0', i, z=1.95, dx=-380, dy=40, dark=.3); side(cv, False); lock(cv, t, 's0b', ([Wd('РАЗ', 5.75), Wd('НА', 5.97, 'r')], Wd('РАЗ', 6.07)), 1040, 540, 600, tilt=(0, 22, 2))
    else:
        sing(cv, 'c0', i, lambda c: crowd(c, t, [('kenesary', 250, 900), ('ablai', 1200, 900)], 6.24), z=1.5, dx=-60); grad(cv, .58)
        lock(cv, t, 's0c', ([Wd('ДА', 6.24), Wd('АТА', 6.55), Wd('БАБА', 6.84, 'r')],), W/2, 905, 940, tilt=(8, 0, 0))

def s1(cv, t):   # Сып-смело тұрып берді қасқайып — тот же дубль до «қасқайып»
    i = idx('c0', t)
    if t < 7.98: sing(cv, 'c0', i, lambda c: ghost(c, t, 7.2, 'СЫП', 400, 700), z=1.62, dx=-50); grad(cv, .6); lock(cv, t, 's1a', ([Wd('СЫП', 7.22), Wd('СМЕЛО', 7.44)],), W/2, 905, 900, tilt=(8, 0, 0)); ui(cv)
    elif t < 8.5: sing(cv, 'c0', i, dx=300, z=1.6, dark=.3); side(cv, True); lock(cv, t, 's1b', (Wd('ТҰРЫП', 7.98), Wd('БЕРДІ', 8.26)), 400, 540, 600, tilt=(0, -24, -2))
    else: sing(cv, 'c1' if t < 8.95 else 'c2', idx('c1' if t < 8.95 else 'c2', t), lambda c: ghost(c, t, 8.5, 'ҚАСҚАЙЫП', 440, 620, a=.95, track=.06), mono=True, dark=.35); grad(cv, .6); lock(cv, t, 's1c', (Wd('ҚАСҚАЙЫП', 8.52),), W/2, 910, 800, tilt=(8, 0, 0))

def s2(cv, t):   # Бұл сөзімді Әл-Фараби, Қашқари, Дулати
    if t < 9.72: sing(cv, 'c2', idx('c2', t), dark=.5, z=1.1, dx=-120); grad(cv, .5); lock(cv, t, 's2a', ([Wd('БҰЛ', 9.0), Wd('СӨЗІМДІ', 9.22)],), W/2, 870, 1060, tilt=(8, 0, 0)); return
    for t0, t1, nm, ph in [(9.72, 10.44, 'ӘЛ-ФАРАБИ', ['u_farabi', 'farabi', 'farabi2']), (10.44, 10.96, 'ҚАШҚАРИ', ['u_kashgari', 'kashgari']), (10.96, 11.54, 'ДУЛАТИ', ['u_dulati1', 'u_dulati2'])]:
        if t0 <= t < t1:
            k = int((t-t0)/.125); cv[:] = face(ph[k % len(ph)], mono=(1., .3)[k % 2], fw=.29, ey=.37); zoom(cv, 1+.1*(t-t0)); grad(cv, .42, .95)
            lock(cv, t, ('s2', nm), (Wd(nm, t0, 'g', .08),), W/2, 860, 1080, tilt=(8, 0, 0), cool=.35)

def s3(cv, t):   # Ұлы ғұламалар растайды — постер из четырёх учёных
    foot(cv, 'cara', 1.5, None, .22); ghost(cv, t, 11.58, 'ҰЛЫ', 270, 400, a=.85, w=1240)
    for i, (n, x, h) in enumerate([('baitursyn2', 230, 760), ('margulan2', 1200, 760), ('shokan', 560, 860), ('satpaev', 900, 830)]):
        e = ease((t-11.5-i*.07)/.3); put(cv, cutout(n, None, True, h), x, H-h/2+40+(1-e)*500, 1+.02*(t-11.5), a=min(1, e*1.5))
    grad(cv, .5, .97); lock(cv, t, 's3', (Wd('ҒҰЛАМАЛАР', 11.74),), W/2, 830, 1100, tilt=(8, 0, 0)); script(cv, t, 12.5, 'растайды', W/2+330, 960, 140)

def s4(cv, t):   # Сол кезеңде, жат жерлерде қазекең
    if t < 13.7: foot(cv, 'cara', t-12.98+.2, None, 1.0, con=1.3); lock(cv, t, 's4a', (Wd('КЕЗЕҢДЕ', 13.22, 's', .14),), W/2, 420, 1040, push=.05); script(cv, t, 12.96, 'сол', 330, 300, 130)
    elif t < 14.46: foot(cv, 'camel', t-13.7+.3, None, .62); side(cv, False, .6); lock(cv, t, 's4b', (Wd('ЖАТ', 13.72, 'r'), Wd('ЖЕРЛЕРДЕ', 13.95)), 960, 560, 760, tilt=(0, 20, 2))
    else: foot(cv, 'rideC', t-14.46+.3, None, .62); grad(cv, .4); lock(cv, t, 's4c', (Wd('ҚАЗЕКЕҢ', 14.47, 'g'),), W/2, 830, 1160, tilt=(8, 0, 0))

def s5(cv, t):   # Қазақтың қанын бір түнде шашпайды
    i = idx('c3', t)
    if t < 15.72: sing(cv, 'c3', i, lambda c: ghost(c, t, 14.98, 'ҚАЗАҚТЫҢ', 400, 640, col=(205, 214, 232), a=.5, track=.06)); grad(cv, .55); lock(cv, t, 's5a', (Wd('ҚАНЫН', 15.48, 'r', .1),), W/2, 880, 900, tilt=(8, 0, 0))
    elif t < 16.2: foot(cv, 'cara', t-15.7+1.5, None, .7); lock(cv, t, 's5b', ([Wd('БІР', 15.74), Wd('ТҮНДЕ', 15.94)],), W/2, 480, 980)
    else: sing(cv, 'c3', i, dx=-120, z=1.1, dark=.3); grad(cv, .5); lock(cv, t, 's5c', (Wd('ШАШПАЙДЫ', 16.22, 'r'),), W/2, 880, 1080, tilt=(8, 0, 0))

def s6(cv, t):   # Ұлт жолында, кілт қолында — кадр в рамке + картинки рядом
    im = np.zeros_like(cv); foot(im, 's4', t-16.975, (235, 238, 245), 1.0, z=1.05, con=1.3); im = cv2.resize(im, (1080, 810)).clip(0, 255).astype(np.uint8)
    cv2.rectangle(im, (0, 0), (1079, 809), (225, 225, 230), 2); anim(cv, np.dstack([im, np.full(im.shape[:2], 255, np.uint8)]), t, 17.0, W/2, 530, 'pop', dur=.2, drift=.02)
    anim(cv, card('bayraq', 300, 448, WHT, b=1), t, 17.25, 1240, 290, 'down'); anim(cv, card('kj', 300, 400, WHT, b=1), t, 17.77, 205, 790, 'up')
    if t < 17.75: lock(cv, t, 's6a', ([Wd('ҰЛТ', 17.07, 'r'), Wd('ЖОЛЫНДА', 17.28)],), W/2+40, 860, 760)
    else: lock(cv, t, 's6b', ([Wd('КІЛТ', 17.77, 'r'), Wd('ҚОЛЫНДА', 17.97)],), W/2+90, 860, 760)

def s7(cv, t):   # 1465 барлығын бастайды
    foot(cv, 'rideA', t-18.5+.4, None, .34); lock(cv, t, 's7', ([Wd(d, x, 'g', 0) for d, x in zip('1465', (18.48, 18.85, 19.06, 19.25))],), W/2, 400, 1100, maxh=540, push=.03, cool=.5)
    lock(cv, t, 's7b', (Wd('БАРЛЫҒЫН', 19.7, 's', .3),), W/2, 820, 900, push=.02); script(cv, t, 20.22, 'бастайды', W/2+240, 955, 170)

def s8(cv, t):   # Жыр шумақтарын түнімен жазып терлейм
    i = idx('c5', t)
    if t < 21.98: sing(cv, 'c5', i, dx=430, z=1.06, dark=.35); side(cv, True); lock(cv, t, 's8a', (Wd('ЖЫР', 20.97, 'r'), Wd('ШУМАҚТАРЫН', 21.25)), 395, 560, 620, tilt=(0, -22, -2))
    elif t < 22.7:
        def rows(c):
            for q in range(6): put(c, white('ТҮНІМЕН ЖАЗЫП ТҮНІМЕН ЖАЗЫП', 120, .08), W/2+(-1)**q*((t-22)*500-80), 100+q*180, a=.16)
        sing(cv, 'c5', i, rows, mono=True, dark=.25); grad(cv, .55); script(cv, t, 22.0, 'түнімен', 400, 870, 150); lock(cv, t, 's8b', (Wd('ЖАЗЫП', 22.5),), 980, 900, 560, tilt=(8, 0, 0))
    else: sing(cv, 'c5', i, lambda c: ghost(c, t, 22.71, 'ТЕРЛЕЙМ', 420, 720, a=.95, track=.08), dark=.3); grad(cv, .6); lock(cv, t, 's8c', (Wd('ТЕРЛЕЙМ', 22.73),), W/2, 910, 780, tilt=(8, 0, 0))

def s9(cv, t):   # Рейхстагқа ту тігем, маған керегі Берлин
    if t < 23.98: foot(cv, 'kat', .55+(t-23.4), None, .7, con=1.3); cv *= (.35+.65*np.clip(yy/H*1.8-.35, 0, 1))[..., None].astype(np.float32); lock(cv, t, 's9a', (Wd('РЕЙХСТАГҚА', 23.48),), W/2, 240, 1220, tilt=(-8, 0, 0))
    elif t < 24.48: foot(cv, 'flagA', t-23.98+.3, None, .62, con=1.9); side(cv, False); lock(cv, t, 's9b', (Wd('ТУ', 23.98, 'r', .2), Wd('ТІГЕМ', 24.13)), 1010, 560, 620, tilt=(0, 20, 2))
    elif t < 25.2: foot(cv, 'storm' if t < 24.85 else 'gate', (t-24.5+.3) if t < 24.85 else 1.1+t-24.85, None, .6, con=1.3); script(cv, t, 24.48, 'маған', 480, 380, 150, dur=.2); lock(cv, t, 's9c', (Wd('КЕРЕГІ', 24.75),), W/2+60, 590, 900, tilt=(0, -14, 0))
    else: foot(cv, 'flagB', t-25.2+.35, None, .66, con=1.7); grad(cv, .5, .9); lock(cv, t, 's9d', (Wd('БЕРЛИН', 25.23, 'r', .1),), W/2, 850, 1160, tilt=(8, 0, 0)); script(cv, t, 25.55, '1945', 1190, 990, 100)

def s10(cv, t):  # Мені жер қылам деген адамдардың өздерін жерлейм
    i = idx('c6', t)
    if t < 27.0: sing(cv, 'c6', i, lambda c: ghost(c, t, 26.2, 'ЖЕР', 420, 700)); grad(cv, .5); lock(cv, t, 's10a', ([Wd('МЕНІ', 25.98), Wd('ЖЕР', 26.2, 'r'), (Wd('ҚЫЛАМ', 26.4), Wd('ДЕГЕН', 26.72))],), W/2, 860, 1080, tilt=(8, 0, 0))
    elif t < 27.84: foot(cv, 'cavH', t-27.0, None, .62); grad(cv, .5); lock(cv, t, 's10b', (Wd('АДАМДАРДЫҢ', 27.0),), W/2, 870, 1200, tilt=(8, 0, 0))
    elif t < 28.2: foot(cv, 'cavB', t-27.84+.1, None, .55); lock(cv, t, 's10c', (Wd('ӨЗДЕРІН', 27.84),), W/2, 560, 1040, tilt=(0, -16, -2))
    else: sing(cv, 'c6', i, lambda c: ghost(c, t, 28.22, 'ЖЕРЛЕЙМ', 430, 720, a=.95, track=.08), mono=True, dark=.3); grad(cv, .6); lock(cv, t, 's10d', (Wd('ЖЕРЛЕЙМ', 28.24),), W/2, 910, 780, tilt=(8, 0, 0))

HERO = [(29.05, 29.95, 'ryskulbek', 'ҚАЙРАТ', 'РЫСҚҰЛБЕКОВ'), (29.95, 30.9, 'asanova', 'ЛӘЗЗАТ', 'АСАНОВА'), (30.9, 31.75, None, 'СӘБИРА', 'МҰХАМЕДЖАНОВА'), (31.75, 33.1, 'sypataev', 'ЕРБОЛ', 'СЫПАТАЕВ')]
def s11(cv, t):  # Елді ел қылам деген адамдарды… — герои Желтоқсана: спокойно, без тряски и вспышек
    for t0, t1, n, a, b in HERO:
        if t0 <= t < t1 or (t < 29.05 and t0 == 29.05):
            u = max(0, t-t0); al = min(1, .2+u/.18)
            if n:
                f = face(n, 1., .30 if n != 'sypataev' else .24, .40)*.95; f = cv2.warpAffine(f, np.float32([[1+.03*u, 0, -260 if n != 'sypataev' else -400], [0, 1+.03*u, -10*u]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
                cv[:] = f*al; side(cv, False, .85); x, w = 1060, 560
            else: cv[:] = (9+10*np.exp(-(((xx-W/2)/520)**2+((yy-470)/360)**2)))[..., None].astype(np.float32); x, w = W/2, 900
            lock(cv, max(t, t0)+.5, ('h', a), (Wd(a, t0, 's', .08), Wd(b, t0, 'd', .04)), x, 480, w, a=al, push=.02)
            small(cv, 'ЖЕЛТОҚСАН  ·  1986', x, 220 if n else 180, 20, al)
    cur = [w for w in WORDS if w[0] == 11 and w[2] <= t+.03]
    if cur: put(cv, _script(cur[-1][1].lower(), 100, (245, 245, 245)), W/2, 955)

def s12(cv, t):  # Е шибальский эррейн!
    i = idx('c7', t); k = int((t-33)/.125)
    if t < 33.8: sing(cv, 'c7', i, lambda c: ghost(c, t, 33.15, 'ШИБАЛЬСКИЙ', 400, 640, a=.9, track=.04), z=1.08+.06*(k % 2), mono=k % 4 == 3, dark=.35); grad(cv, .6); lock(cv, t, 's12a', ([Wd('Е', 33.1), Wd('ШИБАЛЬСКИЙ', 33.17)],), W/2, 910, 1040, tilt=(8, 0, 0))
    else: sing(cv, 'c7', i, lambda c: ghost(c, t, 33.78, 'ЭРРЕЙН', 420, 720, col=(226, 14, 34) if k % 2 else (230, 234, 242), a=.95, track=.08), z=1.2, mono=k % 2 == 0, dark=.3); grad(cv, .6); lock(cv, t, 's12b', (Wd('ЭРРЕЙН!', 33.8),), W/2, 900, 760, tilt=(8, 0, 0))

def s13(cv, t):  # Біліп жүр, менің атам Жәнібек пен Керей
    if t < 34.98: foot(cv, 's7', t-34.39, None, .72, z=1.06, con=1.3); grad(cv, .5); lock(cv, t, 's13a', ([Wd('БІЛІП', 34.44), Wd('ЖҮР', 34.73, 'r')],), W/2, 880, 980, tilt=(8, 0, 0))
    elif t < 35.68: foot(cv, 's7', t-34.39, None, .5, z=1.25, con=1.3); script(cv, t, 35.0, 'менің', 1060, 440, 150, dur=.2); lock(cv, t, 's13b', (Wd('АТАМ', 35.24, 'r', .1),), W/2, 870, 800, tilt=(8, 0, 0))
    else:
        a = t < 36.2; cv[:] = face('janibek' if a else 'kerei', .35, .29 if a else .25, .36); zoom(cv, 1+.06*(t-(35.7 if a else 36.2))); grad(cv, .42, .95)
        if a: lock(cv, t, 's13c', (Wd('ЖӘНІБЕК', 35.7, 'g', .08),), W/2, 860, 1100, tilt=(8, 0, 0), cool=.35); script(cv, t, 36.08, 'пен', 1230, 985, 110, dur=.1)
        else: lock(cv, t, 's13d', (Wd('КЕРЕЙ', 36.2, 'g', .08),), W/2, 850, 940, tilt=(8, 0, 0), cool=.35)

def end(cv, t):
    foot(cv, 'cara', t-36.9+.6, None, .9); put(cv, cutout('kj', None, True, 1000), W/2+360, 620+60*(1-ease((t-36.92)/.4)), a=ease((t-36.9)/.3))
    lock(cv, t, 'end', (Wd('1465', 36.95, 'g', .06),), 430, 470, 680, cool=.4); ui(cv)
    if t < 38.2: script(cv, t, 37.25, 'Қазақ хандығы', 470, 720, 125)
    else: script(cv, t, 38.2, 'Ал сен ше?', 440, 730, 155, dur=.35)     # вопрос зрителю → ролик замыкается на хук

# −3…0 c: хук. Взгляд в камеру + вопрос, потом глаза певца и предков чередуются всё быстрее
GAZE = {'ablai': .90, 'bogenbai2': .67, 'u_farabi': .69, 'abulkhair': .64, 'shokan': .62, 'karasai3': .71, 'margulan2': .70}      # имя: масштаб, чтобы расстояние между глаз совпало
FLIP = [-1.5, -1.25, -1., -.875, -.75, -.667, -.583, -.5, -.433, -.367]   # моменты смены лиц
@functools.lru_cache(30)
def me(i, fw):
    im = cv2.imread(f'{WORK}/hook/e_{i:02d}.png'); s = fw*W/(.30*im.shape[1]); ex, ey = EYES[i]
    o = cv2.warpAffine(im, np.float32([[s, 0, W/2-ex*s], [0, s, .40*H-ey*s]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    g = (o @ np.float32([.3, .5, .2]))[..., None]; o = o*.25+g*.75; o = cv2.addWeighted(o, 1.6, cv2.GaussianBlur(o, (0, 0), 3), -.6, 0); return np.clip((o-105)*1.35+92, 0, 255)
EYES = {7: (578, 400), 8: (568, 395), 9: (563, 393), 10: (567, 393), 11: (568, 395), 12: (582, 400)}      # середина между глазами в кадре
def hook(cv, t):
    p = 7+min(4.99, (t+3)*2.2); i, u = int(p), p % 1
    if t < -1.5:
        cv[:] = me(i, .46)*(1-u)+me(i+1, .46)*u; zoom(cv, 1+.07*(t+3), .40); cv *= (1-.55*np.clip(((xx-W/2)/820)**2+((yy-.42*H)/640)**2, 0, 1))[..., None].astype(np.float32); grad(cv, .48, .97)
        lock(cv, t, 'hk', ([Wd('СЕН', -3.3), Wd('КІМНІҢ', -2.5)], Wd('ҰРПАҒЫСЫҢ?', -2.0, 'r')), W/2, 800, 980, tilt=(8, 0, 0), push=.02)
    else:
        k = max(n for n, x in enumerate(FLIP) if x <= t); own = k in (0, 2, 4) or t >= FLIP[-1]; n = list(GAZE)[max(0, (k-1)//2 if k < 5 else k-3)]
        im = me(i, .62).copy() if own else face(n, 1., GAZE[n], .40).copy(); zoom(im, 1+.05*(t+1.5), .40)
        h = 215*(1 if t < -.3 else max(0, 1-((t+.3)/.16))**1.5); m = (np.abs(yy-.40*H) < h)[..., None]; cv[:] = im*m     # щель с глазами захлопывается перед ударом
        for s in (-1, 1):
            if h > 4: cv2.line(cv, (0, int(.40*H+s*h)), (W, int(.40*H+s*h)), (235, 235, 235), 2)
        if t < -.3: lock(cv, t, 'hk2', ([Wd('СЕН', -3), Wd('КІМНІҢ', -3), Wd('ҰРПАҒЫСЫҢ?', -3, 'r')],), W/2, 860, 1120, push=0)

WORDS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'words.json')))
SC = [(-9, hook), (0, intro), (4.5, s0), (7.2, s1), (8.98, s2), (11.54, s3), (12.95, s4), (14.97, s5), (17.03, s6), (18.47, s7), (20.95, s8), (23.45, s9), (25.97, s10), (29.0, s11), (33.1, s12), (34.42, s13), (36.92, end)]
CALM = (29.0, 33.1)
HITS = [-3.0, -2.5, -2.0, -1.5, 0., 4.0, 4.95, 7.2, 8.5, 9.72, 10.44, 10.96, 14.47, 15.48, 18.5, 20.22, 22.71, 23.5, 25.23, 28.22, 33.15, 33.78, 35.24, 35.7, 36.2]
CUTS = [s[0] for s in SC[2:] if s[0] not in (4.5, 29.0)]+[0., 4.95, 8.5, 15.72, 22.7, 28.2]
def render(i):
    t = i/FPS-HOOK+1e-4; cv = np.zeros((H, W, 3), np.float32); [s for s in SC if s[0] <= t][-1][1](cv, t); cv = bloom(cv)
    if CALM[0] <= t < CALM[1]: return finish(cv, i)
    d = min([t-h for h in HITS if t >= h] or [9]); sh = 9*max(0, 1-d/.18); sp = int(11*max(0, 1-d/.13)); fl = None
    for a in CUTS:
        if 0 <= t-a < .1: cv = cv*(1.9-9*(t-a)); fl = ((255, 255, 255), max(0, .35-(t-a)*4))      # засветка вместо цветной вспышки
    return finish(cv, i, sh, sp, fl)
if __name__ == '__main__':
    if sys.argv[1] == 'still':
        for x in sys.argv[3:]: cv2.imwrite(f'{sys.argv[2]}/f_{float(x):06.2f}.jpg', cv2.resize(render(round((float(x)+HOOK)*FPS)), (720, 540), interpolation=cv2.INTER_AREA))
    else:
        a, b, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
        p = subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset veryfast -crf 12 -threads 1 -pix_fmt yuv420p {out}'.split(), stdin=subprocess.PIPE)
        for i in range(a, b): p.stdin.write(render(i).tobytes())
        p.stdin.close(); p.wait()
