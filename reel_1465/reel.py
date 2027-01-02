"""Сцены ролика «1465». t=0 — начало песни (перед ним хук −3…0), куплет с t=5; доли бита ровно каждые 0.5 с (120 BPM)."""
import sys, subprocess, json, functools
from typo import *
from mix import *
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
        grad(cv, .48, .92); nm = nm.title(); h = min(290, 1180/(len(nm)*.47)); kz = set(sc.lower()) & set('әғқңөұүһ'); T0 = k*.25-.06
        mix(cv, t, [(nm, T0, 'x', int(h), W/2, 850, (CR, WH)[k % 2]), (sc, T0, 'i' if kz else 'g', 100 if kz else 215, W/2+min(430, len(nm)*.2*h), 985, PK)], push=0)
    else:
        foot(cv, 'cavA', t-4+.4, None, .3); mix(cv, t, [('1465', 4.0, 'x', 640, W/2, 560, CR), ('Қазақ хандығы', 4.04, 'i', 110, W/2+90, 860, WH)]); ui(cv)

def crowd(c, t, names, t0):   # предки поднимаются за спиной
    foot(c, 'cavC', t-t0+.1, None, .3); c[:] = cv2.GaussianBlur(c, (0, 0), 4)
    for i, (n, x, h) in enumerate(names): e = ease((t-t0-i*.1)/.3); put(c, cutout(n, None, True, h), x, H-h/2+60+(1-e)*420, 1+.05*(t-t0), a=.85*min(1, e*1.4))
def s0(cv, t):   # Жау келгенде раз на раз да ата-баба — один дубль: голова поднимается ровно к слову «Жау»
    i = idx('c0', t)
    if t < 5.75:
        def back(c): foot(c, 'cavA', .2+t-4.5, None, .2+.3*ease((t-4.9)/.2), z=1.04+.1*(t-4.5)); c[:] = cv2.GaussianBlur(c, (0, 0), 3); big(c, t, 4.95, 'ЖАУ', 400, 700, a=.9)
        sing(cv, 'c0', i, back, z=1.42+.16*(t-4.5)+.1*ease((t-4.95)/.15)*(t >= 4.95), dx=-60); cv *= .55+.45*ease((t-4.5)/.5); grad(cv, .58)
        mix(cv, t, [('Жау', 4.95, 'g', 260, 330, 850, CR), ('келгенде', 5.21, 'b', 130, 900, 905, WH)])
    elif t < 6.24: sing(cv, 'c0', i, z=1.95, dx=-380, dy=40, dark=.3); side(cv, False); mix(cv, t, [('раз', 5.75, 'l', 130, 950, 400, WH), ('на', 5.97, 'b', 110, 1200, 405, WH, 'box'), ('раз', 6.07, 'x', 330, 1080, 610, CR)])
    else:
        sing(cv, 'c0', i, lambda c: crowd(c, t, [('kenesary', 250, 900), ('ablai', 1200, 900)], 6.24), z=1.5, dx=-60); grad(cv, .58)
        mix(cv, t, [('да', 6.24, 'l', 120, 400, 860, WH), ('ата', 6.55, 'b', 170, 640, 880, WH), ('баба', 6.84, 'g', 280, 1000, 900, CR)])

def s1(cv, t):   # Сып-смело тұрып берді қасқайып — тот же дубль до «қасқайып»
    i = idx('c0', t)
    if t < 7.98: sing(cv, 'c0', i, lambda c: big(c, t, 7.2, 'СЫП', 400, 700), z=1.62, dx=-50); grad(cv, .6); mix(cv, t, [('сып', 7.22, 'b', 150, 450, 890, WH), ('смело', 7.44, 'g', 280, 870, 910, CR)]); ui(cv)
    elif t < 8.5: sing(cv, 'c0', i, dx=300, z=1.6, dark=.3); side(cv, True); mix(cv, t, [('тұрып', 7.98, 'x', 260, 390, 470, CR), ('берді', 8.26, 'g', 240, 430, 660, WH)])
    else: sing(cv, 'c1' if t < 8.95 else 'c2', idx('c1' if t < 8.95 else 'c2', t), lambda c: big(c, t, 8.5, 'ҚАСҚАЙЫП', 440, 620, a=.95), mono=True, dark=.35); grad(cv, .6); mix(cv, t, [('[қасқайып]', 8.52, 'b', 130, W/2, 910, CR)])

def s2(cv, t):   # Бұл сөзімді Әл-Фараби, Қашқари, Дулати
    if t < 9.72: sing(cv, 'c2', idx('c2', t), dark=.5, z=1.1, dx=-120); grad(cv, .5); mix(cv, t, [('бұл', 9.0, 'l', 130, 380, 830, WH), ('сөзімді', 9.22, 'b', 170, 790, 900, CR)]); return
    for t0, t1, nm, ph in [(9.72, 10.44, 'Әл-Фараби', ['u_farabi', 'farabi', 'farabi2']), (10.44, 10.96, 'Қашқари', ['u_kashgari', 'kashgari']), (10.96, 11.54, 'Дулати', ['u_dulati1', 'u_dulati2'])]:
        if t0 <= t < t1:
            k = int((t-t0)/.125); cv[:] = face(ph[k % len(ph)], mono=(1., .3)[k % 2], fw=.29, ey=.37); zoom(cv, 1+.1*(t-t0)); grad(cv, .42, .95)
            mix(cv, t, [(nm, t0, 'x', 265, W/2, 860, CR)])

def s3(cv, t):   # Ұлы ғұламалар растайды — постер из четырёх учёных
    foot(cv, 'cara', 1.5, None, .22); big(cv, t, 11.58, 'ҰЛЫ', 270, 400, a=.85, w=1240)
    for i, (n, x, h) in enumerate([('baitursyn2', 230, 760), ('margulan2', 1200, 760), ('shokan', 560, 860), ('satpaev', 900, 830)]):
        e = ease((t-11.5-i*.07)/.3); put(cv, cutout(n, None, True, h), x, H-h/2+40+(1-e)*500, 1+.02*(t-11.5), a=min(1, e*1.5))
    grad(cv, .5, .97); mix(cv, t, [('ғұламалар', 11.74, 'b', 165, W/2-40, 830, CR), ('растайды', 12.5, 'g', 240, 960, 965, WH)])

def s4(cv, t):   # Сол кезеңде, жат жерлерде қазекең
    if t < 13.7: foot(cv, 'cara', t-12.98+.2, None, 1.0, con=1.3); mix(cv, t, [('сол', 12.96, 'g', 250, 400, 290, PK), ('кезеңде', 13.22, 'b', 190, 770, 430, WH)])
    elif t < 14.46: foot(cv, 'camel', t-13.7+.3, None, .62); side(cv, False, .6); mix(cv, t, [('жат', 13.72, 'x', 380, 1030, 470, RD), ('жерлерде', 13.95, 'g', 220, 1000, 740, WH)])
    else: foot(cv, 'rideC', t-14.46+.3, None, .62); grad(cv, .4); mix(cv, t, [('қазекең', 14.47, 'x', 330, W/2, 850, CR)])

def s5(cv, t):   # Қазақтың қанын бір түнде шашпайды
    i = idx('c3', t)
    if t < 15.72: sing(cv, 'c3', i, lambda c: big(c, t, 14.98, 'ҚАЗАҚТЫҢ', 400, 640, a=.5)); grad(cv, .55); mix(cv, t, [('қанын', 15.48, 'x', 270, W/2, 870, RD)])
    elif t < 16.2: foot(cv, 'cara', t-15.7+1.5, None, .7); mix(cv, t, [('бір', 15.74, 'g', 280, 430, 420, WH), ('түнде', 15.94, 'b', 190, 850, 490, CR)])
    else: sing(cv, 'c3', i, dx=-120, z=1.1, dark=.3); grad(cv, .5); mix(cv, t, [('шашпайды', 16.22, 'b', 165, W/2, 890, WH, 'box')])

def s6(cv, t):   # Ұлт жолында, кілт қолында — кадр в рамке + картинки рядом
    im = np.zeros_like(cv); foot(im, 's4', t-16.975, (235, 238, 245), 1.0, z=1.05, con=1.3); im = cv2.resize(im, (1080, 810)).clip(0, 255).astype(np.uint8)
    cv2.rectangle(im, (0, 0), (1079, 809), (225, 225, 230), 2); anim(cv, np.dstack([im, np.full(im.shape[:2], 255, np.uint8)]), t, 17.0, W/2, 530, 'pop', dur=.2, drift=.02)
    anim(cv, card('bayraq', 300, 448, WHT, b=1), t, 17.25, 1240, 290, 'down'); anim(cv, card('kj', 300, 400, WHT, b=1), t, 17.77, 205, 790, 'up')
    if t < 17.75: mix(cv, t, [('ұлт', 17.07, 'x', 200, 480, 850, CR), ('жолында', 17.28, 'g', 210, 930, 880, WH)])
    else: mix(cv, t, [('кілт', 17.77, 'x', 200, 540, 850, CR), ('қолында', 17.97, 'b', 120, 975, 880, WH)])

def s7(cv, t):   # 1465 барлығын бастайды
    foot(cv, 'rideA', t-18.5+.4, None, .34); mix(cv, t, [(d, x, 'x', 600, X, 480, CR) for d, x, X in zip('1465', (18.48, 18.85, 19.06, 19.25), (270, 560, 860, 1160))])
    mix(cv, t, [('барлығын', 19.7, 'l', 130, 420, 840, WH), ('бастайды', 20.22, 'g', 235, 1000, 940, PK)])

def s8(cv, t):   # Жыр шумақтарын түнімен жазып терлейм
    i = idx('c5', t)
    if t < 21.98: sing(cv, 'c5', i, dx=430, z=1.06, dark=.35); side(cv, True); mix(cv, t, [('Жыр', 20.97, 'g', 320, 400, 430, CR), ('шумақтарын', 21.25, 'i', 100, 400, 640, WH)])
    elif t < 22.7:
        def rows(c):
            for q in range(6): put(c, white('ТҮНІМЕН ЖАЗЫП ТҮНІМЕН ЖАЗЫП', 120, .08), W/2+(-1)**q*((t-22)*500-80), 100+q*180, a=.16)
        sing(cv, 'c5', i, rows, mono=True, dark=.25); grad(cv, .55); mix(cv, t, [('түнімен', 22.0, 'i', 130, 380, 870, WH), ('жазып', 22.5, 'g', 280, 930, 900, CR)])
    else: sing(cv, 'c5', i, lambda c: big(c, t, 22.71, 'ТЕРЛЕЙМ', 420, 720, a=.95), dark=.3); grad(cv, .6); mix(cv, t, [('терлейм', 22.73, 'c', 320, W/2, 870, PK)])

def s9(cv, t):   # Рейхстагқа ту тігем, маған керегі Берлин
    if t < 23.98: foot(cv, 'kat', .55+(t-23.4), None, .7, con=1.3); cv *= (.35+.65*np.clip(yy/H*1.8-.35, 0, 1))[..., None].astype(np.float32); mix(cv, t, [('Рейхстагқа', 23.48, 'x', 290, W/2, 230, CR)])
    elif t < 24.48: foot(cv, 'flagA', t-23.98+.3, None, .62, con=1.9); side(cv, False); mix(cv, t, [('ту', 23.98, 'x', 520, 1070, 400, RD), ('тігем', 24.13, 'g', 280, 1050, 790, WH)])
    elif t < 25.2: foot(cv, 'storm' if t < 24.85 else 'gate', (t-24.5+.3) if t < 24.85 else 1.1+t-24.85, None, .6, con=1.3); mix(cv, t, [('маған', 24.48, 'l', 140, 440, 400, WH), ('керегі', 24.75, 'g', 330, 850, 560, CR)])
    else: foot(cv, 'flagB', t-25.2+.35, None, .66, con=1.7); grad(cv, .5, .9); mix(cv, t, [('Берлин', 25.23, 'x', 380, W/2, 830, RD), ('[1945]', 25.55, 'l', 100, 1130, 990, WH)])

def s10(cv, t):  # Мені жер қылам деген адамдардың өздерін жерлейм
    i = idx('c6', t)
    if t < 27.0: sing(cv, 'c6', i, lambda c: big(c, t, 26.2, 'ЖЕР', 420, 700)); grad(cv, .5); mix(cv, t, [('мені', 25.98, 'l', 130, 230, 850, WH), ('жер', 26.2, 'x', 290, 640, 850, RD), ('қылам', 26.4, 'b', 130, 1020, 810, CR), ('деген', 26.72, 'g', 200, 1030, 950, WH)])
    elif t < 27.84: foot(cv, 'cavH', t-27.0, None, .62); grad(cv, .5); mix(cv, t, [('адамдардың', 27.0, 'b', 165, W/2, 870, CR)])
    elif t < 28.2: foot(cv, 'cavB', t-27.84+.1, None, .55); mix(cv, t, [('өздерін', 27.84, 'b', 200, W/2, 560, WH, 'box')])
    else: sing(cv, 'c6', i, lambda c: big(c, t, 28.22, 'ЖЕРЛЕЙМ', 430, 720, a=.95), mono=True, dark=.3); grad(cv, .6); mix(cv, t, [('жерлейм', 28.24, 'g', 340, W/2, 880, CR)])

HERO = [(29.05, 29.95, 'ryskulbek', 'ҚАЙРАТ', 'РЫСҚҰЛБЕКОВ'), (29.95, 30.9, 'asanova', 'ЛӘЗЗАТ', 'АСАНОВА'), (30.9, 31.75, None, 'СӘБИРА', 'МҰХАМЕДЖАНОВА'), (31.75, 33.1, 'sypataev', 'ЕРБОЛ', 'СЫПАТАЕВ')]
def s11(cv, t):  # Елді ел қылам деген адамдарды… — герои Желтоқсана: спокойно, без тряски и вспышек
    for t0, t1, n, a, b in HERO:
        if t0 <= t < t1 or (t < 29.05 and t0 == 29.05):
            u = max(0, t-t0); al = min(1, .2+u/.18)
            if n:
                f = face(n, 1., .30 if n != 'sypataev' else .24, .40)*.95; f = cv2.warpAffine(f, np.float32([[1+.03*u, 0, -260 if n != 'sypataev' else -400], [0, 1+.03*u, -10*u]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
                cv[:] = f*al; side(cv, False, .85); x, w = 1060, 560
            else: cv[:] = (9+10*np.exp(-(((xx-W/2)/520)**2+((yy-470)/360)**2)))[..., None].astype(np.float32); x, w = W/2, 900
            mix(cv, max(t, t0)+.5, [(a.title(), t0, 'b', 150, x, 430, CR), (b.title(), t0, 'l', 74, x, 555, WH)], push=.02, a=al)
            small(cv, 'ЖЕЛТОҚСАН  ·  1986', x, 220 if n else 180, 20, al)
    cur = [w for w in WORDS if w[0] == 11 and w[2] <= t+.03]
    if cur: w = cur[-1][1].lower(); kz = set(w) & set('әғқңөұүһ'); mix(cv, t+.1, [(w, cur[-1][2], 'l' if kz else 'g', 90 if kz else 170, W/2, 950, WH)], push=0)

def s12(cv, t):  # Е шибальский эррейн!
    i = idx('c7', t); k = int((t-33)/.125)
    if t < 33.8: sing(cv, 'c7', i, lambda c: big(c, t, 33.15, 'ШИБАЛЬСКИЙ', 400, 640, a=.9), z=1.08+.06*(k % 2), mono=k % 4 == 3, dark=.35); grad(cv, .6); mix(cv, t, [('е', 33.1, 'l', 160, 215, 895, WH), ('шибальский', 33.17, 'i', 150, 780, 900, CR)])
    else: sing(cv, 'c7', i, lambda c: big(c, t, 33.78, 'ЭРРЕЙН', 420, 720, a=.95), z=1.2, mono=k % 2 == 0, dark=.3); grad(cv, .6); mix(cv, t, [('эррейн!', 33.8, 'c', 340, W/2, 880, WH)])

def s13(cv, t):  # Біліп жүр, менің атам Жәнібек пен Керей
    if t < 34.98: foot(cv, 's7', t-34.39, None, .72, z=1.06, con=1.3); grad(cv, .5); mix(cv, t, [('біліп', 34.44, 'g', 300, 450, 860, CR), ('жүр', 34.73, 'b', 180, 930, 890, WH)])
    elif t < 35.68: foot(cv, 's7', t-34.39, None, .5, z=1.25, con=1.3); mix(cv, t, [('менің', 35.0, 'l', 140, 1060, 430, WH), ('атам', 35.24, 'g', 400, W/2, 850, CR)])
    else:
        a = t < 36.2; cv[:] = face('janibek' if a else 'kerei', .35, .29 if a else .25, .36); zoom(cv, 1+.06*(t-(35.7 if a else 36.2))); grad(cv, .42, .95)
        if a: mix(cv, t, [('Жәнібек', 35.7, 'x', 300, W/2, 850, CR), ('пен', 36.08, 'l', 120, 1270, 600, WH)])
        else: mix(cv, t, [('Керей', 36.2, 'x', 330, W/2, 850, CR)])

def end(cv, t):
    foot(cv, 'cara', t-36.9+.6, None, .9); put(cv, cutout('kj', None, True, 1000), W/2+360, 620+60*(1-ease((t-36.92)/.4)), a=ease((t-36.9)/.3))
    mix(cv, t, [('1465', 36.95, 'x', 410, 465, 480, CR)]); ui(cv)
    if t < 38.2: mix(cv, t, [('Қазақ хандығы', 37.25, 'i', 82, 450, 705, WH)])
    else: mix(cv, t, [('ал', 38.2, 'l', 120, 150, 725, WH), ('сен', 38.35, 'g', 250, 400, 715, CR), ('ше?', 38.6, 'b', 120, 700, 730, WH, 'box')])     # вопрос зрителю → ролик замыкается на хук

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
        mix(cv, t, [('Сен', -3.3, 'g', 340, 380, 750, CR), ('кімнің', -2.5, 'b', 165, 910, 785, WH), ('ұрпағысың?', -2.0, 'b', 140, W/2, 950, WH, 'box')], push=.02)
    else:
        k = max(n for n, x in enumerate(FLIP) if x <= t); own = k in (0, 2, 4) or t >= FLIP[-1]; n = list(GAZE)[max(0, (k-1)//2 if k < 5 else k-3)]
        im = me(i, .62).copy() if own else face(n, 1., GAZE[n], .40).copy(); zoom(im, 1+.05*(t+1.5), .40)
        h = 215*(1 if t < -.3 else max(0, 1-((t+.3)/.16))**1.5); m = (np.abs(yy-.40*H) < h)[..., None]; cv[:] = im*m     # щель с глазами захлопывается перед ударом
        for s in (-1, 1):
            if h > 4: cv2.line(cv, (0, int(.40*H+s*h)), (W, int(.40*H+s*h)), (235, 235, 235), 2)
        if t < -.3: mix(cv, t, [('Сен', -3.3, 'g', 170, 290, 850, CR), ('кімнің', -3.3, 'b', 85, 570, 865, WH), ('ұрпағысың?', -3.3, 'b', 85, 1010, 865, WH, 'box')], push=0)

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
