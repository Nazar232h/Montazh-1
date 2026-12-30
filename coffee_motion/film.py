"""Моушн-ролик 4:3 под звук кофейного видео. python3 film.py still t1 t2… | chunk a b out.mp4"""
import sys, subprocess, math, random
from kit import *
FPS, DUR = 60, 51.0

def f2(a, b, t): return a + 2 * (int(clamp(t, 0, 99) * 30 / 2) % max(1, (b - a) // 2))   # вырезки «на двойках», 15 к/с

def s01(c, t):   # Армысыздар! … жек көремін
    c.clear(PAPER); L = 'Армысыздар!'
    z = io(pr(t, .78, .42)); x = 720
    if z < 1:
        s = mix(178, 92, z); st = typed(L, pr(t, .1, .55)); y = mix(610, 170, z)
        w = tw(L, 'mont800', s, -.035); text(c, st, x - w / 2, y, 'mont800', s, INK, 1, 'l')
        cx = x - w / 2 + tw(st, 'mont800', s, -.035) + 16
        c.drawRect(skia.Rect.MakeXYWH(cx, y - s * .92, 9, s * 1.14), P(RED, 1 - z))
    else: text(c, L, x, 170, 'mont800', 92)
    b = 1 + .0 * t
    words(c, [('баршаларыңызды', .84)], 720, 350, 'onest500', 58, t)
    words(c, [('шын жүректен', 1.5, None, 'cav7')], 720, 470, 'cav7', 96, t, COFFEE)
    S = 'ЖЕК КӨРЕМІН'; st = typed(S, pr(t, 2.05, .62)); sz = 168; w = tw(S, 'mont900', sz, -.04)
    pc = pr(t, 2.66, .12); gl = pr(t, 2.66, .16)
    if gl > 0:
        r = (720 - w / 2 - 44, 640, w + 88, 260); c.drawRect(skia.Rect.MakeXYWH(r[0], r[1], r[2] * out(gl), r[3]), P(YEL))
        for i, (px, py) in enumerate([(r[0], r[1]), (r[0] + r[2], r[1]), (r[0], r[1] + r[3]), (r[0] + r[2], r[1] + r[3])]):
            q = out(pr(t, 2.72 + i * .025, .1)); c.drawRect(skia.Rect.MakeXYWH(px - 13 * q, py - 13 * q, 26 * q, 26 * q), P(RED))
    text(c, st, 720 - w / 2, 830, 'mont900', sz, INK, 1, 'l')
    if 1.95 < t < 2.66: c.drawRect(skia.Rect.MakeXYWH(720 - w / 2 + tw(st, 'mont900', sz, -.04) + 12, 672, 8, 190), P(RED))
    m = out(pr(t, 1.9, .7)); 
    if m > 0: cursor(c, mix(1500, 1010, m), mix(1150, 800, m), 1.5, math.sin(math.pi * pc) if pc < 1 else 0, mix(30, 0, m))

def s02(c, t):   # жалпы, айтып жатқаным ғой — ночь, текст за спиной
    u = t - 2.95; tm = u * .68; im = frame('ski', tm); k = 2.0 * (1.06 - .03 * u); y0 = -int(300 * k)
    e = expo(pr(u, 0, .55)); m = mix(140, 0, e); c.clear(PAPER)
    c.save(); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(m, m * .75, W - m, H - m * .75), m * .5, m * .5), True)
    ox = (W - 720 * k) / 2; c.save(); c.translate(ox, y0); c.scale(k, k); c.drawImage(im, 0, 0, SAMP); c.restore()
    linear(c, 0, 0, 0, 420, [0xCC0A1030, 0x000A1030])
    e2 = out(pr(t, 3.0, .4)); text(c, 'ЖАЛПЫ,', 720, 320 + (1 - e2) * 80, 'mont900', 288, 0xFFBFD8FF, e2, blur=(1 - e2) * 24)
    fi = int(tm * 30 + 1e-4) + 1
    if fi <= 69: cut(c, 'ski', fi, ox, y0, k)
    linear(c, 0, 760, 0, H, [0, 0xD9060A1C])
    words(c, [('айтып', 3.42), ('жатқаным', 3.68), ('ғой,', 4.08)], 720, 880, 'mont800', 84, t, WHITE)
    words(c, [('біліп', 4.3, None, 'cav7'), ('жүрсін', 4.58, None, 'cav7'), ('деп', 4.86, None, 'cav7')], 720, 990, 'cav7', 104, t, YEL)
    c.restore()

def s03(c, t):   # араласатын адам емессіңдер
    c.clear(0xFFFBF3EE); r = random.Random(4); u = t - 5.16
    W_ = ['сен', 'сен де', 'ол', 'олар', 'анау', 'мынау', 'сендер', 'бәрің']
    for i in range(34):
        an = r.uniform(0, 6.28); d = r.uniform(.55, 1.15); sp = r.uniform(.8, 1.25); g = .55 + expo(pr(u, 0, .8)) * .45 + u * .16 * sp
        x = 720 + math.cos(an) * 800 * d * g; y = 540 + math.sin(an) * 560 * d * g
        if abs(y - 540) < 190 and abs(x - 720) < 560: continue
        text(c, W_[i % 8], x, y, 'onest500', r.choice([30, 36, 46]), r.choice([RED, 0xFFFF7A66, 0xFF55494A, 0xFFB9A9A5]), pr(u, i * .008, .25), blur=max(0, (d - .85) * 9))
    k = io(pr(t, 5.56, .24))
    words(c, [('араласатын', 5.16), ('адам', 5.56)], 720, mix(570, 440, k), 'mont800', 128, t)
    p = pr(t, 5.76, .4); w = pill(c, 'емессіңдер', 690, 650, 104, RED, WHITE, p, 'onest600')
    q = out(pr(t, 5.98, .35)); 
    if q > 0:
        X = 690 + (w or 0) / 2; cx = X + 95 * q - 10; c.drawCircle(cx, 650, 89 * back(q), P(RED))
        c.drawRect(skia.Rect.MakeLTRB(X - 60, 625, cx, 675), P(RED))
        c.save(); c.translate(cx, 650); c.scale(q, q); st = P(WHITE, Style=skia.Paint.kStroke_Style, StrokeWidth=15, StrokeCap=skia.Paint.kRound_Cap)
        c.drawLine(-30, -30, 30, 30, st); c.drawLine(30, -30, -30, 30, st); c.restore()

def s04(c, t):   # колесо фраз
    c.clear(0xFF0D0B0E); glow(c, 720, 540, 760, 0x55372A55)
    L = ['амал жоқ', 'сөйлесу керек', 'араласу керек', 'өмірдің заңы сондай']; T = [6.66, 7.02, 7.84, 8.5]
    pos = sum(io(pr(t, a - .16, .3)) for a in T[1:]); pos -= 3 * (1 - expo(pr(t, 6.56, .55)))
    for i in range(-7, 12):
        d = i - pos; y = 540 + d * 148
        if abs(d) > 4.2: continue
        n = 1 - clamp(abs(d)); s = L[i % 4]
        c.save(); c.translate(720, y); c.scale(1 - .035 * abs(d), 1 - .1 * abs(d))
        text(c, s, 0, 40, 'onest600', 116, mixc(0xFF4A434F, WHITE, io(n)), clamp(1.1 - abs(d) * .25), blur=max(0, abs(d) - 1) * 2.2); c.restore()
    act = L[int(round(pos)) % 4]; w = tw(act, 'onest600', 116) / 2 + 46; q = 1 - clamp(abs(pos - round(pos)) * 6); 
    for sx in (-1, 1):
        for sy in (-1, 1): c.drawRect(skia.Rect.MakeXYWH(720 + sx * w - 8, 540 + sy * 82 - 8, 16, 16), P(YEL, q * pr(t, 6.9, .1)))

def s05(c, t):   # әй, мейлі — кофе ішейік
    u = t - 9.5; k = expo(pr(u, 0, .5)); c.clear(0xFF0D0B0E); c.drawCircle(720, 540, 1000 * k + 60, P(RED))
    words(c, [('әй,', 9.5), ('мейлі', 9.6)], 720, 330, 'cav7', 130, t, 0xFFFFD9CC)
    S = 'кофе ішейік'; sz = 206; w = tw(S, 'mont800', sz, -.035); p = io(pr(t, 9.72, .72)); R = 105; x = mix(720 - w / 2 - 60, 720 + w / 2 + 40, p); xg = x + 330 * out(pr(t, 10.2, .35))
    c.saveLayer(); text(c, S, 720, 630, 'mont800', sz, WHITE)
    q = P(WHITE); q.setShader(skia.GradientShader.MakeLinear([(xg - 330, 0), (xg, 0)], [WHITE, 0xFFFFFF])); q.setBlendMode(skia.BlendMode.kDstIn); c.drawPaint(q); c.restore()
    kx = out(pr(t, 10.36, .35)); r = mix(R, 175, back(kx)) if kx else R; y = mix(560, 850, kx); x = mix(x, 720, kx)
    if p < 1 or kx > 0:
        c.drawCircle(x, y, r * out(pr(t, 9.7, .2)), P(WHITE))
        if kx > 0:
            blob(c, ring(x, y, 135 * kx, 135 * kx, 16), COFFEE, t, 3); blob(c, ring(x, y, 92 * kx, 92 * kx, 12), 0xFF8A4B22, t, 4, 3); heart(c, x, y + 4, 58 * kx, 0xFFFFE7C9, t, 2)
            stroke(c, ring(x + r + 26, y, 40, 46, 12, -2)[:9], WHITE, t, 22, 1, 6)

def s06(c, t):   # тәулігіне бір литр: шкала
    c.clear(PAPER); u = t - 10.78; p = io(pr(t, 11.15, 1.15)); glow(c, 1440 * p, 640, 700, 0x66FF9A4A)
    words(c, [('негізі', 10.8), ('тәулігіне', 11.08)], 720, 220, 'onest600', 84, t)
    v = int(round(p * 1000)); n = f'{v}' if v < 1000 else '1'; 
    pop = pr(t, 12.28, .3); s = 280 * (1 + .12 * math.sin(math.pi * pop))
    if v < 1000: text(c, f'{v}', 735, 520, 'mont900', 280, COFFEE, al='r'); text(c, '/1000 мл', 760, 520, 'mont300', 130, 0xFFB9A498, al='l')
    else: text(c, '1 литр', 720, 530, 'mont900', s, COFFEE)
    x1 = 120 + 1200 * max(p, .06); R = 85; y = 720
    c.drawRoundRect(skia.Rect.MakeXYWH(120, y - R, 1200, 2 * R), R, R, P(0xFFE8DCD1))
    c.save(); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(120, y - R, 1200, 2 * R), R, R), True)
    q = P(WHITE); q.setShader(skia.GradientShader.MakeLinear([(120, 0), (x1, 0)], [0xFF2B120A, 0xFF7A3B17, 0xFFE07A22])); c.drawRoundRect(skia.Rect.MakeLTRB(120, y - R, x1, y + R), R, R, q)
    r = random.Random(3)
    for i in range(16):
        bx = 150 + r.random() * 1150; by = y + 70 - ((t * r.uniform(60, 150) + i * 40) % 150)
        if bx < x1 - 60: c.drawCircle(bx, by, r.uniform(4, 12), P(WHITE, .22))
    c.restore()
    words(c, [('кофе', 12.1, None, 'cav7'), ('ішемін', 12.36, None, 'cav7')], 720, 960, 'cav7', 130, t, RED)

def s07(c, t):   # көп емес, аз да емес
    pal = [(0xFFFF8A2B, 0xFF6E2300), (0xFFFFC93C, 0xFF7A4200)]; i = t >= 13.72; k = io(pr(t, 13.6, .34))
    c.clear(pal[0][0]); 
    if k > 0: c.drawRect(skia.Rect.MakeXYWH(0, H * (1 - k), W, H * k), P(pal[1][0]))
    glow(c, 720, 620, 700, 0x77FFF0C0)
    def big(a, b, off, al):
        e = out(pr(t, a[1], .35)); text(c, a[0], 720 + off, 330 + (1 - e) * 60, 'mont900', 330, al, e, blur=(1 - e) * 20)
        e = out(pr(t, b[1], .35)); text(c, b[0], 720 + off, 640 + (1 - e) * 60, 'mont900', 330, al, e, blur=(1 - e) * 20)
    big(('КӨП', 12.76), ('ЕМЕС', 12.98), -1600 * k, 0xFFFFF4E2); 
    if k > 0: big(('АЗ ДА', 13.6), ('ЕМЕС', 13.98), 1600 * (1 - k), 0xFFFFFFFF)
    f = f2(485, 552, t - 12.76); z = 1.52 + .02 * (t - 12.76); x = W - 719 * z + 2; y = H - 700 * z + 40 + 300 * (1 - expo(pr(t, 12.7, .5)))
    cut(c, 'cof', f, x, y, z, outline=5, ocol=WHITE); 
    p = pr(t, 14.4, .4); pill(c, 'өз мөлшеріммен', 720, 960, 88, INK, WHITE, p, dot=LIME)

def s08(c, t):   # арақ емес қой
    c.clear(0xFFE4E6EA); x = 1120; u = out(pr(t, 15.22, .3)); 
    c.save(); c.translate(x, 560); c.rotate(-8 + 4 * math.sin(t * 9)); c.scale(back(u), back(u))
    blob(c, [(-90, 330), (-95, 40), (-88, -40), (-40, -110), (-38, -260), (38, -260), (40, -110), (88, -40), (95, 40), (90, 330)], 0xFF9BE8F5, t, 4, 1, BLUE, 12)
    blob(c, [(-70, 60), (70, 60), (72, 240), (-72, 240)], WHITE, t, 3, 2); blob(c, [(-46, -330), (46, -330), (46, -262), (-46, -262)], RED, t, 3, 3); text(c, '40°', 0, 180, 'mont900', 82, BLUE); c.restore()
    q = pr(t, 15.72, .16); q2 = pr(t, 15.84, .16)
    if q > 0: stroke(c, [(x - 230, 250), (x, 560), (x + 230, 880)], RED, t, 42, 5, 4, p=q)
    if q2 > 0: stroke(c, [(x + 230, 250), (x, 560), (x - 230, 880)], RED, t, 42, 5, 5, p=q2)
    words(c, [('арақ', 15.24)], 90, 420, 'mont800', 210, t, al='l'); words(c, [('емес қой', 15.5)], 90, 590, 'mont800', 150, t, RED, al='l')
    words(c, [('ішіп', 15.84), ('жатқаным', 16.02)], 95, 730, 'onest500', 92, t, 0xFF5B6068, al='l')

def s09(c, t):   # кофе — кәдімгі шай сияқты, сәл қоюлау
    c.clear(PAPER); k = io(pr(t, 17.72, .3)); y = -1080 * k
    c.save(); c.translate(0, y)
    words(c, [('кофе —', 16.56)], 100, 330, 'mont800', 170, t, COFFEE, al='l')
    e = back(pr(t, 16.62, .4)); 
    if e > .01:
        c.save(); c.translate(1080, 270); c.rotate(5 * e); c.scale(e, e); card(c, frame('cof', 42.6 + (t - 16.5)), (-250, -185, 500, 370), 34, .48, .54, 1.45); c.restore()
    words(c, [('кәдімгі', 16.9)], 100, 640, 'onest500', 130, t, 0xFF7B6A60, al='l')
    e = back(pr(t, 17.1, .4))
    if e > .01: cup(c, 770, 610, 1.35 * e, t, 0xFFC98A2B, WHITE); steam(c, 770, 490, 110, t, 0xFFD8B79A, a=e)
    words(c, [('шай', 17.24), ('сияқты,', 17.42)], 1340 - tw('шай сияқты,', 'mont800', 170, -.035), 940, 'mont800', 170, t, al='l'); c.restore()
    if k > 0:
        c.save(); c.translate(0, 1080 + y); c.clipRect(skia.Rect.MakeWH(W, H)); g = pr(t, 17.95, .55); c.clear(mixc(0xFFEBC8A0, 0xFF2A1108, io(g)))
        words(c, [('сәл', 17.8)], 720, 330, 'cav7', 170, t, 0xFFFFE9D0)
        w = min(900, 300 + 100 * int(g * 6.99)); text(c, 'қоюлау', 720, 660, f'mont{w}', 290, WHITE, pr(t, 17.86, .15), tr=-.03)
        words(c, [('брат', 18.38)], 720, 860, 'onest500', 90, t, 0xFFE8A060); c.restore()

def granny(c, x, y, s, t, col, seed):
    sip = clamp(math.sin((t * 2.6 + seed * 1.7)) * 2); blink = (t * .8 + seed * .37) % 1 < .12
    c.save(); c.translate(x, y + math.sin(t * 5 + seed) * 5); c.scale(s, s)
    blob(c, [(-150, 260), (-150, 90), (-95, 10), (0, -10), (95, 10), (150, 90), (150, 260)], col, t, 4, seed)
    for i in range(7): flower(c, -120 + 40 * i, 200 - 60 * (i % 2), 22, t, seed + i)
    blob(c, [(-104, 60), (-112, -60), (-78, -150), (0, -182), (78, -150), (112, -60), (104, 60), (50, 118), (0, 132), (-50, 118)], WHITE, t, 3, seed + 1)
    blob(c, ring(0, -48, 66, 72, 14), 0xFFF2B98C, t, 2, seed + 2); 
    stroke(c, [(-100, -88), (-50, -138), (0, -152), (50, -138), (100, -88)], [PINK, BLUE, RED][seed % 3], t, 13, 2, seed)
    for sx in (-1, 1):
        stroke(c, [(sx * 40, -56), (sx * 28, -66 if not blink else -54), (sx * 15, -56)], INK, t, 7, 1, seed + sx); blob(c, ring(sx * 40, -30, 13, 10, 8), 0xFFFF7D6B, t, 1, seed)
    stroke(c, [(-15, -14), (0, -5), (15, -14)], 0xFF9A2A1A, t, 7, 1, seed); c.restore()
    cup(c, x + 6 * s, y + mix(120, 20, sip) * s, .62 * s, t, 0xFF8BBF2E, [YEL, CYAN, WHITE][seed % 3], seed=seed)

def s10(c, t):   # апашкалар мен самаурын
    c.clear(0xFF0B7A4B); 
    for i in range(12):
        an = i * math.pi / 6 + t * .12; pa = skia.Path(); pa.moveTo(720, 470); pa.lineTo(720 + 1500 * math.cos(an), 470 + 1500 * math.sin(an)); pa.lineTo(720 + 1500 * math.cos(an + .26), 470 + 1500 * math.sin(an + .26)); pa.close(); c.drawPath(pa, P(0xFF0F8F58))
    r = random.Random(2)
    for i in range(20): flower(c, r.uniform(0, W), r.uniform(20, 560), r.uniform(18, 34), t, i, s=out(pr(t, 18.8 + i * .03, .3)) * .9)
    # самовар
    e = back(pr(t, 20.2, .45), 1.4)
    if e > 0:
        c.save(); c.translate(720, 668); c.scale(e * 1.12, e * 1.12); G = 0xFFFFB21A; D = 0xFFD9760A
        blob(c, [(-34, -300), (34, -300), (40, -200), (-40, -200)], D, t, 3, 1); blob(c, [(-110, -205), (110, -205), (96, -168), (-96, -168)], G, t, 3, 2)
        for sx in (-1, 1): stroke(c, [(sx * 140, -110), (sx * 205, -120), (sx * 205, -40), (sx * 135, -30)], RED, t, 22, 2, 3 + sx)
        blob(c, [(-140, -150), (-160, -60), (-120, 60), (-58, 130), (58, 130), (120, 60), (160, -60), (140, -150), (0, -178)], G, t, 4, 4)
        blob(c, [(-100, 130), (100, 130), (128, 172), (-128, 172)], D, t, 3, 5); stroke(c, [(-104, -110), (-118, -50), (-92, 30)], 0xFFFFE9A0, t, 15, 2, 6)
        flower(c, 0, -60, 66, t, 3); 
        blob(c, [(-20, 60), (20, 60), (24, 104), (-24, 104)], D, t, 2, 7); stroke(c, [(-34, 56), (34, 56)], RED, t, 14, 1, 8); c.restore()
        if t > 20.5: stroke(c, [(720, 775), (720 + 3 * math.sin(t * 20), 830), (720, 880)], 0xFF8BBF2E, t, 12, 1, 9); cup(c, 720, 900, .8, t, 0xFF8BBF2E)
    for i, (x, a, col) in enumerate([(250, 18.8, VIOLET), (1190, 18.98, ORANGE)]):
        q = back(pr(t, a, .45), 1.5)
        if q > 0: granny(c, x, 700 + (1 - q) * 600, 1.32, t, col, i + 1)
    q = back(pr(t, 19.2, .45), 1.5) * (1 - io(pr(t, 20.1, .25)))
    if q > 0.01: granny(c, 720, 700 + (1 - q) * 700, 1.32, t, BLUE, 3)
    linear(c, 0, 0, 0, 300, [0xC0043D25, 0x00043D25])
    if t < 20.2: words(c, [('апашкалар', 19.18)], 720, 190, 'mont800', 150, t, WHITE)
    elif t < 21.55: words(c, [('бір', 20.24), ('самаурын', 20.54), ('көк шайды', 21.0, LIME)], 720, 185, 'mont800', 96, t, WHITE)
    else:
        words(c, [('«как делать нечего»', 21.6, None, 'cav7')], 720, 130, 'cav7', 110, t, YEL); words(c, [('тастайды', 22.42), ('ғой', 22.78)], 720, 250, 'mont800', 100, t, WHITE)
    # счётчик чашек
    n = int(clamp((t - 21.2) / 1.7) * 12)
    for i in range(n): cup(c, 95 + i * 113.6, 1030 - (0 if i % 2 else 26), .5, t, 0xFF8BBF2E, [WHITE, YEL, CYAN, 0xFFFFB3D6][i % 4], seed=i)

def s11(c, t):   # антонимі
    k = expo(pr(t, 23.0, .5)); d = 40 * (1 - k); c.clear(0xFF0B7A4B)
    pa = skia.Path(); xa, xb = mix(W + 200, 830, k), mix(W + 200, 610, k); pa.addPoly([skia.Point(xa, 0), skia.Point(W + 9, 0), skia.Point(W + 9, H), skia.Point(xb, H)], True); c.drawPath(pa, P(0xFF2A1108))
    cup(c, 350, 400, 1.9, t, 0xFF8BBF2E, WHITE); steam(c, 350, 240, 120, t, LIME, 3, 48, 11)
    e = back(pr(t, 23.1, .4)); 
    if e > .01:
        c.save(); c.translate(1100, 400); c.scale(e * 1.9, e * 1.9)
        blob(c, [(-72, -84), (72, -84), (58, 92), (-58, 92)], 0xFFF3E3D2, t, 2, 1); blob(c, [(-64, -40), (64, -40), (53, 84), (-53, 84)], COFFEE, t, 2, 2); blob(c, ring(0, -42, 64, 13, 12), 0xFFE39A4A, t, 2, 3)
        stroke(c, [(66, -50), (112, -40), (106, 30), (62, 36)], 0xFFF3E3D2, t, 15, 1, 4); c.restore(); steam(c, 1100, 215, 110, t, ORANGE, 3, 48, 11)
    words(c, [('көк шай', 23.94)], 330, 740, 'onest600', 92, t, LIME); words(c, [('ал кофе', 23.06)], 1120, 740, 'onest600', 92, t, ORANGE)
    p = pr(t, 24.38, .4); S = 'АНТОНИМІ'
    if p > 0:
        e = out(p); sz = 238; c.save(); c.clipPath(pa, skia.ClipOp.kDifference, True); text(c, S, 720, 960 + 90 * (1 - e), 'mont900', sz, WHITE, e, blur=16 * (1 - e)); c.restore()
        c.save(); c.clipPath(pa, True); text(c, S, 720, 960 + 90 * (1 - e), 'mont900', sz, 0xFFFFB061, e, blur=16 * (1 - e)); c.restore()

def s12(c, t):   # қайта-қайта: поток карточек
    c.clear(0xFFFFF2E4); glow(c, 1300, 0, 900, 0x88FFA24D); u = t - 25.12
    clips = [2.0, 5.3, 6.6, 11.3, 13.3, 15.6, 22.8, 26.0, 31.0, 35.8, 38.4]; adv = u * 1.25 + 1.6 * expo(pr(u, 0, .8))
    c.save(); c.translate(720, 500); c.rotate(-11); 
    for row in range(3):
        for i in range(-3, 5):
            j = i + 0; off = (adv * (1 if row % 2 else -1) * .9) % 1; x = (i + off) * 480 - 240; y = (row - 1) * 390
            idx = int(i - math.floor(adv * (1 if row % 2 else -1) * .9) + row * 4) % len(clips)
            if abs(x) > 1150: continue
            card(c, frame('cof', clips[idx] + u * .5), (x - 220, y - 175, 440, 350), 30, .5, .55, 1.25, .16)
    c.restore(); a = pr(u, .2, .3); linear(c, 0, 0, 0, H, [0x00FFF2E4, 0x33FFF2E4, 0xFFFFF2E4, 0xFFFFF2E4], [0, .45, .74, 1])
    w = [('кейде', 25.16)]; words(c, [('кейде', 25.16), ('қайта-қайта', 25.6, RED, 'mont800')], 720, 890, 'mont800', 128, t)
    words(c, [('кофе', 26.0), ('жасауға', 26.3), ('ерінсем…', 26.72)], 720, 1010, 'onest500', 84, t, 0xFF5C463A)

def s13(c, t):   # термосқа бір литр эспрессо
    c.clear(0xFF2FC7E8); u = t - 27.3; glow(c, 720, 560, 800, 0x99EFFFFF)
    e = out(pr(t, 27.3, .35)); text(c, 'ТЕРМОСҚА', 720, 350 + 80 * (1 - e), 'mont900', 226, 0xFFFFFFFF, e, blur=(1 - e) * 20)
    f = f2(601, 646, u) if u < 1.48 else 645; z = 1.56; x = 720 - 400 * z; y = H - 690 * z + 40 + 380 * (1 - expo(pr(u, 0, .5)))
    cut(c, 'cof', f, x, y, z, outline=5, ocol=PINK if tick(t, 4) % 2 else YEL)
    r = random.Random(1)
    for i, (fx, fy) in enumerate([(150, 560), (110, 860), (300, 1000), (1270, 540), (1340, 820), (1130, 1010), (250, 700), (1190, 700)]): flower(c, fx, fy, 62, t, i, s=back(pr(t, 27.5 + i * .06, .35)))
    pill(c, 'бір литр', 330, 470, 82, INK, WHITE, pr(t, 27.76, .35), dot=YEL); pill(c, 'эспрессо', 1120, 470, 82, COFFEE, 0xFFFFE3C4, pr(t, 28.42, .35), dot=ORANGE)
    q = out(pr(t, 28.82, .3)); 
    if q: words(c, [('жинап', 28.8, None, 'cav7'), ('тастаймын', 29.0, None, 'cav7')], 720, 985, 'cav7', 150, t, WHITE)

def s14(c, t):   # 10·12·13 рет — число за спиной
    c.clear(0xFFF1ECFF); glow(c, 720, 500, 900, 0x88FFFFFF); T = [(30.56, '10'), (31.2, '12'), (31.88, '13')]
    n = [s for a, s in T if t >= a - .05]; a = max([x for x, _ in T if t >= x - .05] or [0])
    if n:
        e = out(pr(t, a - .05, .3)); text(c, n[-1], 720, 740 + 120 * (1 - e), 'mont900', 900, BLUE, e, blur=(1 - e) * 26, tr=-.06)
    else: words(c, [('осы', 29.52), ('құрылғымен', 29.78)], 720, 250, 'mont800', 128, t, BLUE)
    f = f2(885, 1000, t - 29.5); z = 1.5; x = W - 719 * z + 2; y = H - 690 * z + 40 + 380 * (1 - expo(pr(t, 29.46, .5)))
    cut(c, 'cof', f, x, y, z, outline=5, ocol=WHITE)
    # подписи-выноски
    q = out(pr(t, 29.9, .35)) * (1 - pr(t, 30.45, .15))
    if q > 0: stroke(c, [(330, 450), (420, 540), (590, 610)], RED, t, 9, 3, 1, q, q); text(c, 'шамамен', 300, 410, 'cav7', 110, RED, pr(t, 30.0, .2))
    pill(c, 'рет жасаймын ғой', 720, 965, 82, BLUE, WHITE, pr(t, 32.18, .4))

def s15(c, t):   # ыстық эспрессо үнемі дайын — строка-интерфейс
    im = frame('cof', 46.0 + (t - 33.0) * .9); cover(c, im, (0, 0, W, H), .55, .57, 1.08 + .03 * (t - 33)); linear(c, 0, 0, 0, H, [0x77170804, 0x55170804, 0xB0170804], [0, .5, 1])
    e = back(pr(t, 33.0, .4), 1.2); w = 1060 * e; h = 170; r = skia.Rect.MakeXYWH(720 - w / 2, 455, w, h)
    if e > .02:
        c.drawRoundRect(r, 44, 44, P(0xFF1A0D08, .5)); c.drawRoundRect(r, 44, 44, P(WHITE, .9, Style=skia.Paint.kStroke_Style, StrokeWidth=4))
    S = 'ыстық эспрессо'; st = typed(S, pr(t, 33.05, .6)); q = pr(t, 33.05, .1); text(c, st, 250, 568, 'onest500', 84, WHITE, q, 'l')
    if int(t * 5) % 2 == 0 or t < 33.7: c.drawRect(skia.Rect.MakeXYWH(258 + tw(st, 'onest500', 84), 495, 6, 92), P(ORANGE, q))
    b = pr(t, 33.68, .12); on = pr(t, 34.05, .15)
    c.save(); c.translate(1150, 540); k = back(pr(t, 33.3, .35)) * (1 - .16 * math.sin(math.pi * pr(t, 34.0, .2))); c.scale(k, k); c.drawRoundRect(skia.Rect.MakeXYWH(-62, -62, 124, 124), 32, 32, P(mixc(ORANGE, GREEN, on)))
    s = P(WHITE, Style=skia.Paint.kStroke_Style, StrokeWidth=13, StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join); pa = skia.Path()
    pa.addPoly([skia.Point(-28, 2), skia.Point(-8, 24), skia.Point(30, -22)] if on > .5 else [skia.Point(-26, -4), skia.Point(0, -30), skia.Point(26, -4)], False); c.drawPath(pa, s)
    if on <= .5: c.drawLine(0, -28, 0, 30, s)
    c.restore(); words(c, [('үнемі', 33.72)], 720 - 250, 800, 'mont800', 130, t, WHITE); pill(c, 'дайын', 720 + 250, 756, 108, GREEN, WHITE, pr(t, 34.05, .35), dot=LIME); steam(c, 720, 420, 190, t, WHITE, 5, 90, 12, .85 * pr(t, 33.8, .3))

def night(c, tm, k=1.0, fy=.42): cover(c, frame('ski', tm), (0, 0, W, H), .5, fy, k)
def s16(c, t):   # термосты құшақтап … тауға
    u = t - 34.86; night(c, 28.6 + u * 1.9, 1.05 + .03 * u, .37); linear(c, 0, 0, 0, 600, [0xEE070B24, 0x66070B24, 0], [0, .6, 1])
    p = u / 2.24; X, Y = mix(1640, 330, p), mix(-80, 300, p); glow(c, X, Y, 620, 0x88FF7A30, 1, skia.BlendMode.kScreen); 
    e = back(pr(t, 36.12, .35), 1.6)
    if e > 0:
        z = 1 + .05 * (t - 36.1); c.save(); c.translate(720, 640); c.scale(e * z, e * z); text(c, 'ТАУҒА', 0, 130, 'mont900', 345, WHITE); c.restore()
    comet(c, X, Y, 78, t, -20)
    if t < 36.16: words(c, [('кейде', 34.86), ('термосымды', 35.08)], 720, 560, 'mont800', 116, t, WHITE); words(c, [('құшақтап', 35.5, None, 'cav7')], 720, 700, 'cav7', 170, t, YEL)
    words(c, [('шығып', 36.44), ('кетемін', 36.62)], 720, 950, 'onest600', 100, t, 0xFFCBE6FF)

def s17(c, t):   # кофесіз тауға барудың мән-мағынасы жоқ
    u = t - 37.06; k = 2.0 + .03 * u; tm = 17.24 + u * .68; im = frame('ski', tm); fi = min(599, int(tm * 30 + 1e-4) + 1); fi = max(517, fi); ox = (W - 720 * k) / 2; y0 = -400 * k
    c.save(); c.translate(ox, y0); c.scale(k, k); c.drawImage(im, 0, 0, SAMP); c.restore(); linear(c, 0, 0, 0, 700, [0xFF0C1340, 0x880C1340, 0], [0, .5, 1])
    p = u / 2.55; X, Y = mix(1500, 250, p ** 1.2), mix(-40, 520, p ** 1.3); glow(c, X, Y, 700, 0xAAFF7A30, 1, skia.BlendMode.kScreen)
    e = out(pr(t, 37.12, .4)); text(c, 'КОФЕСІЗ', 720, 330 + 80 * (1 - e), 'mont900', 300, 0xFFFFE2C7, e, blur=22 * (1 - e)); comet(c, X, Y, 92 + 40 * p, t, -28)
    if tm < 18.98: cut(c, 'ski', fi, ox, y0, k)
    linear(c, 0, 640, 0, H, [0, 0xF2070817]); words(c, [('тауға', 37.66), ('барудың', 38.0)], 720, 925, 'mont800', 84, t, WHITE)
    words(c, [('мән-мағынасы', 38.4), ('жоқ', 39.0, 0xFFFF5A36), ('сияқты', 39.2)], 720, 1022, 'mont800', 84, t, WHITE)
    b = pr(t, 39.38, .3)
    if b > 0: boom(c, X, Y, b, t)
def boom(c, x, y, b, t):
    for k, col in ((1.0, 0xFFE0A200), (.88, YEL), (.6, 0xFFFFF0A0)):
        R = 1700 * io(b) * k; blob(c, [(x + math.cos(i * math.pi / 11) * R * (1 + .13 * (i % 2)), y + math.sin(i * math.pi / 11) * R * (1 + .13 * (i % 2))) for i in range(22)], col, t, 14, int(k * 9))

def s18(c, t):   # Crack Coffee Roasters
    c.clear(0xFFFFF0A0); g = io(pr(t, 39.68, .35)); c.drawPaint(P(PAPER, g)); u = t - 39.68
    words(c, [('сондықтан', 39.72), ('мына', 40.08)], 720, 170, 'onest500', 80, t, 0xFF7B6A60)
    e = back(pr(t, 39.74, .45), 1.4)
    if e > 0:
        c.save(); c.translate(1060, 620); c.rotate(4); c.scale(e, e); card(c, frame('cof', 5.2 + u * .45), (-270, -350, 540, 700), 44, .5, .6, 1.5)
        for i, (fx, fy) in enumerate([(-285, -330), (285, -300), (-300, 330), (290, 340), (0, 380), (300, 40)]): flower(c, fx, fy, 70, t, i, s=back(pr(t, 40.3 + i * .06, .35)))
        c.restore()
    for i, (s, a) in enumerate([('Crack', 40.3), ('Coffee', 40.72), ('Roasters', 41.08)]):
        text(c, typed(s, pr(t, a, .28)), 90, 440 + i * 155, 'mont900', 146, RED if i == 0 else INK, 1, 'l')
    words(c, [('айтарым:', 41.5)], 95, 960, 'cav7', 120, t, COFFEE, al='l')

def s19(c, t):   # чат
    c.clear(0xFF0F7F50); glow(c, 1100, 200, 1000, 0x6646E39A); e = back(pr(t, 41.88, .4), 1.1); 
    c.save(); c.translate(720, 540); c.scale(max(e, .01), max(e, .01)); r = (-600, -330, 1200, 660); shadow(c, r, 40, .3); c.drawRoundRect(skia.Rect.MakeXYWH(*r), 40, 40, P(WHITE))
    for i, col in enumerate((0xFFFF5F57, 0xFFFFBD2E, 0xFF28C840)): c.drawCircle(-550 + i * 42, -285, 13, P(col))
    text(c, 'Crack Coffee Roasters', 0, -272, 'onest600', 36, INK); c.drawRect(skia.Rect.MakeXYWH(-600, -240, 1200, 2), P(0xFFE9E9E9))
    p = pr(t, 41.98, .3); 
    if p > 0:
        q = back(p, 1.2); c.save(); c.translate(560, -190); c.scale(q, q); c.drawRoundRect(skia.Rect.MakeXYWH(-880, 0, 880, 250), 46, 46, P(0xFF0C5B3A)); c.restore()
        words(c, [('жақсы', 42.0), ('қарым-', 42.3)], -280, -90, 'onest600', 71, t, WHITE, al='l'); words(c, [('қатынаста', 42.5), ('болайықшы', 42.86)], -280, 20, 'onest600', 71, t, WHITE, al='l')
    if t > 42.95:
        a = back(pr(t, 42.95, .3)); c.drawCircle(-520, 230, 46 * a, P(RED)); text(c, 'C', -520, 250, 'mont900', 58, WHITE, clamp(a)); c.drawRoundRect(skia.Rect.MakeXYWH(-450, 184, 190 * a, 92), 46, 46, P(0xFFEDEDF0))
        for i in range(3): c.drawCircle(-405 + i * 50, 230 - 10 * max(0, math.sin(t * 14 - i)), 12, P(0xFF9A9AA2, a))
        heart(c, 440, 190, 90 * back(pr(t, 43.0, .3)), PINK, t, 2)
    c.restore()

def s20(c, t):   # дәмді, тамаша — Kaspi
    if t < 44.76:
        im = frame('cof', 44.4 + (t - 43.4) * .8); c.clear(0xFFFF5B2E); m = expo(pr(t, 43.4, .5))
        words(c, [('кофелерің', 43.44)], 720, 170, 'onest600', 88, t, 0xFFFFE0D2)
        k = pr(t, 43.9, .3); e = back(k, 2.2) if k else 0; k2 = pr(t, 44.3, .3)
        c.save(); c.translate(720, 540); c.rotate(-4 * e); c.scale(max(e, .001), max(e, .001)); text(c, 'ДӘМДІ', 0, 30, 'mont900', 370, YEL); c.restore()
        if k2: 
            e2 = back(k2, 2); c.save(); c.translate(720, 840); c.rotate(3 * e2); c.scale(e2, e2); text(c, 'тамаша', 0, 60, 'cav7', 330, WHITE); c.restore()
        for i in range(12): 
            an = i * math.pi / 6; q = out(pr(t, 43.92, .5)); star(c, 720 + math.cos(an) * 760 * q, 560 + math.sin(an) * 540 * q, 58, [YEL, CYAN, WHITE][i % 3], t, i, t, .35)
    else:
        c.clear(WHITE); glow(c, 720, 1180, 900, 0x99FF5A4A); words(c, [('егер', 44.76), ('дәмін', 45.0), ('татқыңыз', 45.3), ('келсе,', 45.76)], 720, 330, 'mont800', 84, t)
        words(c, [('онда', 46.02)], 720, 470, 'onest500', 84, t, 0xFF8A8A92); p = pr(t, 46.2, .4); cl = pr(t, 46.95, .2)
        if cl > 0:
            q = out(pr(t, 47.0, .6)); c.drawRoundRect(skia.Rect.MakeXYWH(720 - 610 - 60 * q, 680 - 90 - 60 * q, 1220 + 120 * q, 180 + 120 * q), 150, 150, P(RED, 1 - q, Style=skia.Paint.kStroke_Style, StrokeWidth=8))
            for i in range(14): an = i * .449; flower(c, 720 + math.cos(an) * (560 + 130 * q), 680 + math.sin(an) * (150 + 230 * q), 46, t, i, s=math.sin(math.pi * clamp(q * .9 + .05)))
        c.save(); c.translate(720, 680); s = 1 - .07 * math.sin(math.pi * cl); c.scale(s, s); pill(c, 'Kaspi-ден сатып алыңдар', 0, 0, 86, RED, WHITE, p, h=2.1); c.restore()
        m = out(pr(t, 46.35, .55)); cursor(c, mix(1500, 1010, m), mix(1200, 700, m), 1.5, math.sin(math.pi * cl), mix(25, 0, m))

def s21(c, t):   # өтеді әйтеуір
    k = expo(pr(t, 47.58, .4)); c.clear(0xFFFF7A2B); glow(c, 720, 420, 900, 0xAAFFD9A0)
    words(c, [('маған', 47.62), ('осы кофе', 47.8)], 720, 200, 'onest600', 96, t, 0xFF5A1F00); e = out(pr(t, 48.16, .35)); text(c, 'ӨТЕДІ', 720, 560 + 90 * (1 - e), 'mont900', 430, WHITE, e, blur=22 * (1 - e))
    f = 1395 + 2 * min(38, int((t - 47.6) * 15)); z = 1.5; cut(c, 'cof', f, 720 - 375 * z, H - 1000 * z + 40 + 380 * (1 - k), z, outline=5, ocol=WHITE if tick(t, 4) % 2 else YEL)
    pill(c, 'әйтеуір', 720, 960, 110, INK, WHITE, pr(t, 48.44, .35), dot=YEL)
    b = pr(t, 49.2, .35)
    if b > 0: c.drawCircle(720, 540, 960 * io(b), P(BLACK))

def s22(c, t):
    c.clear(BLACK); a = 1 - pr(t, 50.55, .4); S = 'm.r.sem'; st = typed(S, pr(t, 49.55, .4)); w = tw(S, 'mont800', 120, -.035)
    text(c, st, 720 - w / 2, 580, 'mont800', 120, WHITE, a, 'l'); 
    if t < 50.5: c.drawRect(skia.Rect.MakeXYWH(720 - w / 2 + tw(st, 'mont800', 120, -.035) + 14, 480, 7, 124), P(RED, a if int(t * 5) % 2 or t < 49.95 else 0))
    text(c, 'кофе · термос · тау', 720, 960, 'onest500', 38, 0xFF9A9A9A, a * pr(t, 49.75, .3))

SC = [(0, s01), (2.95, s02), (5.16, s03), (6.58, s04), (9.5, s05), (10.78, s06), (12.72, s07), (15.22, s08), (16.5, s09), (18.72, s10), (23.02, s11), (25.12, s12), (27.28, s13), (29.48, s14), (32.98, s15), (34.84, s16), (37.06, s17), (39.68, s18), (41.86, s19), (43.4, s20), (47.58, s21), (49.55, s22)]
FOOT = {s02, s15, s16, s17}
def draw(c, t):
    s, fn = [x for x in SC if x[0] <= t + 1e-6][-1]; u = t - s; c.save()
    if fn not in (s01, s05, s11, s18, s22):  # мягкий «удар» на склейке
        z = 1 + .035 * (1 - expo(pr(u, 0, .35))); c.translate(W / 2, H / 2); c.scale(z, z); c.translate(-W / 2, -H / 2)
    fn(c, t); c.restore()
    if fn is not s22: grain(c, tick(t, 15), .10 if fn in FOOT else .06)

def main():
    surf = skia.Surface(W, H); c = surf.getCanvas()
    def shot(t): c.clear(BLACK); draw(c, t); return surf.makeImageSnapshot()
    if sys.argv[1] == 'still':
        for t in sys.argv[3:]: shot(float(t)).save(f'{sys.argv[2]}/f{float(t):05.2f}.jpg', skia.kJPEG, 88)
    else:
        a, b, o = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
        ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'fast', '-crf', '17', '-threads', '2', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', o], stdin=subprocess.PIPE)
        for i in range(a, b): ff.stdin.write(shot(i / FPS).toarray(colorType=skia.kRGBA_8888_ColorType).tobytes())
        ff.stdin.close(); assert ff.wait() == 0
main()
