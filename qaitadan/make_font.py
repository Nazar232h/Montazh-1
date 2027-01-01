"""Adds Kazakh letters to Great Vibes (OFL) -> fonts/QaitadanScript.ttf"""
from fontTools.ttLib import TTFont
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.cu2quPen import Cu2QuPen
f = TTFont('fonts/GreatVibes-Regular.ttf')
gs = f.getGlyphSet(); cm = f.getBestCmap(); upm = f['head'].unitsPerEm; u = upm/1000
new = {}
def bounds(g):
    b = BoundsPen(gs); gs[g].draw(b); return b.bounds
def make(ch, base, extra):
    g = cm[ord(base)]; rec = DecomposingRecordingPen(gs); gs[g].draw(rec)
    pen = TTGlyphPen(None); rec.replay(pen)
    if extra: extra(pen, bounds(g))
    name = 'kz%04X' % ord(ch); new[name] = (pen.glyph(), f['hmtx'][g], ch)
def poly(pen, pts):
    for p in (pts,):
        pen.moveTo(p[0])
        for i in range(1, len(p), 2): pen.qCurveTo(p[i], p[i+1])
        pen.closePath()
def tail(dx=0):
    def e(pen, b):
        x, y = b[2]-62*u+dx*u, 8*u
        poly(pen, [(x, y), (x+30*u, y-60*u), (x-5*u, y-125*u), (x-35*u, y-165*u), (x-95*u, y-160*u),
                   (x-50*u, y-145*u), (x-35*u, y-112*u), (x-15*u, y-60*u), (x-34*u, y), (x-17*u, y+6*u), (x, y)])
    return e
def bar(frac, l, r, h=22):
    def e(pen, b):
        y = b[1]+(b[3]-b[1])*frac; w = b[2]-b[0]; x0, x1 = b[0]+w*l, b[0]+w*r
        poly(pen, [(x0, y), ((x0+x1)/2, y+h*u), (x1, y+h*u*1.2), ((x0+x1)/2, y-h*u*.2), (x0, y-h*u*.5), (x0-4*u, y-h*u*.2), (x0, y)])
    return e
make('ң', 'н', tail()); make('қ', 'к', tail()); make('Қ', 'К', tail(-130))
make('ғ', 'г', bar(.5, .12, .95)); make('ө', 'о', bar(.5, .1, .9)); make('Ө', 'О', bar(.5, .15, .85))
make('ү', 'v', None)
order = f.getGlyphOrder()
for n, (g, m, ch) in new.items():
    f['glyf'][n] = g; f['hmtx'][n] = m
    for t in f['cmap'].tables:
        if t.isUnicode(): t.cmap[ord(ch)] = n
for r in f['name'].names:
    if r.nameID in (1, 4, 6, 16): r.string = 'QaitadanScript'
f.save('fonts/QaitadanScript.ttf')
