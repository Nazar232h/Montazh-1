"""Мини-клип в стиле моушн-референса: герой + светящийся текст, постеры, карточки профиля, смазанные переходы.
python3 motion.py MEDIA_DIR SONG OUT.mp4 [--stills t1,t2,... PNG]"""
import argparse, math, os, subprocess, tempfile
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
from clip import Src, find, load_song, analyse, FOREST, STAGE, TREES, MIRROR, CAM, KID, LAKE, BW, XMAS, NEON
W, H, FPS, DUR = 1080, 1920, 30, 29.4
HERE = os.path.dirname(os.path.abspath(__file__))
RED, WHITE, INK = (255,45,50), (255,255,255), (22,18,18)
# кадр: (источник, старт, скорость, центр x, центр y, зум)
def S(k, t0=0, sp=1, cx=.5, cy=.5, z=1.): return (k, t0, sp, cx, cy, z)
SCENES = [   # (биты, тип, данные)
 (8, 'hero', None),
 (4, 'poster', dict(n=1, title='ДЕТСТВО', sub='01  /  НАЧАЛО', src=S(KID,cx=.37,cy=.28,z=1.75), c=((226,62,42),(66,22,24)))),
 (8, 'cards', dict(name='Маленький я', sub='архив  ·  плёнка и кассета', ava=S(KID,cx=.36,cy=.27,z=2.6), c=(226,62,42),
    shots=[S(CAM,cx=.47,cy=.53,z=1.1), S(KID,cx=.40,cy=.36,z=1.08), S(CAM,cx=.44,cy=.47,z=1.9), S(KID,cx=.36,cy=.28,z=1.9)],
    words=['он ещё','не знает','куда его','занесёт'])),
 (4, 'poster', dict(n=2, title='ТИШИНА', sub='02  /  ЛЕС', src=S(TREES,.4,cx=.57,cy=.44,z=1.25), c=((98,168,140),(18,52,46)))),
 (10,'cards', dict(name='Я в лесу', sub='нет сети  ·  и хорошо', ava=S(TREES,.4,cx=.57,cy=.40,z=1.6), c=(98,168,140),
    shots=[S(FOREST,23,1,.5,.60), S(TREES,.3,1,.55,.48), S(TREES,11.6,1,.45,.5), S(TREES,2.6,1,.6,.45), S(FOREST,34,1,.5,.60,1.25)],
    words=['иногда','я уходил','туда','где тихо','и возвращался'])),
 (4, 'poster', dict(n=3, title='СЦЕНА', sub='03  /  СВЕТ', src=S(STAGE,7.0,cx=.52,cy=.42,z=1.35), c=((96,84,226),(26,20,72)))),
 (8, 'cards', dict(name='Я у сцены', sub='свет  ·  музыка  ·  конфетти', ava=S(STAGE,7.0,cx=.52,cy=.38,z=1.9), c=(96,84,226),
    shots=[S(STAGE,1.0,1,.45,.55), S(STAGE,3.0,1,.5,.55), S(STAGE,5.8,1,.5,.50), S(STAGE,10.8,1,.45,.42)],
    words=['потом','музыка','стала','громче'])),
 (8, 'cards', dict(name='Я сейчас', sub='разные дни  ·  один человек', ava=S(BW,cx=.57,cy=.36,z=2.2), c=(240,160,60),
    shots=[S(MIRROR,.8,1,.5,.40), S(LAKE,cx=.54,cy=.47,z=1.2), S(BW,cx=.55,cy=.42,z=1.15), S(XMAS,cx=.36,cy=.60,z=1.25)],
    words=['менялись','причёски','куртки','города'])),
 (99,'final', None)]
HEROES = [S(KID,cx=.37,cy=.30,z=1.7), S(CAM,cx=.45,cy=.47,z=1.7), S(BW,cx=.57,cy=.38,z=1.7)]
GRID = [S(CAM,cx=.45,cy=.47,z=1.6), S(FOREST,20,.6,.5,.45), S(LAKE,cx=.54,cy=.45,z=1.4), S(MIRROR,4,.6,.5,.4),
        S(KID,cx=.37,cy=.30,z=1.6), S(BW,cx=.57,cy=.38,z=1.5), S(STAGE,11.5,.8,.5,.42), S(TREES,.2,.8,.56,.45),
        S(XMAS,cx=.34,cy=.55,z=1.7), S(NEON,cx=.5,cy=.43,z=1.3)]
out = lambda p: 1-(1-min(max(p,0),1))**4
def back(p): p=min(max(p,0),1)-1; return 1+2.4*p**3+1.4*p**2

# ---------- шрифты и слои (BGRA, float-альфа в uint8) ----------
@lru_cache(None)
def font(kind, size):
    if kind in ('n','i'):
        k = {'n':'normal','i':'italic'}[kind]
        return tuple(ImageFont.truetype(f'{TMP}/{s}-{k}.ttf', size) for s in ('cyrillic','latin'))
    f = {'mono':'JetBrains Mono:style=Medium','inter':'Inter:style=Medium','interb':'Inter:style=ExtraBold'}[kind]
    p = subprocess.run(['fc-match','-f','%{file}',f],capture_output=True,text=True).stdout
    return (ImageFont.truetype(p, size),)*2
def text(d, xy, s, kind, size, fill, anchor='mm'):
    cyr, lat = font(kind, size); fs = [cyr if 'А'<=c<='я' or c in 'Ёё' else lat for c in s]
    w = sum(f.getlength(c) for f,c in zip(fs,s)); x, y = xy
    if anchor[0]=='m': x -= w/2
    for f,c in zip(fs,s): d.text((x,y), c, font=f, fill=fill, anchor='ls' if anchor[1]=='s' else 'lm'); x += f.getlength(c)
    return w
def bgra(im): return cv2.cvtColor(np.asarray(im), cv2.COLOR_RGBA2BGRA)
def paste(dst, lay, cx, cy, sc=1., rot=0., a=1., blur=0):
    """слой по центру (cx,cy) с масштабом, поворотом и смазом по вертикали"""
    if a <= .01: return
    if blur > 2: lay = cv2.blur(lay, (1, int(blur)|1))
    h, w = lay.shape[:2]; M = cv2.getRotationMatrix2D((w/2,h/2), rot, sc); M[:,2] += (cx-w/2, cy-h/2)
    c = cv2.transform(np.float32([[[0,0],[w,0],[w,h],[0,h]]]), M)[0]
    x0,y0 = np.maximum(np.floor(c.min(0)).astype(int)-1,0); x1,y1 = np.minimum(np.ceil(c.max(0)).astype(int)+1,(W,H))
    if x1<=x0 or y1<=y0: return
    M[:,2] -= (x0,y0); l = cv2.warpAffine(lay, M, (int(x1-x0),int(y1-y0)), flags=cv2.INTER_LINEAR)
    al = l[...,3:].astype(np.float32)*(a/255); r = dst[y0:y1,x0:x1]
    r[:] = (r*(1-al)+l[...,:3]*al).astype(np.uint8)
@lru_cache(None)
def rmask(w, h, r):
    m = Image.new('L',(w*2,h*2)); ImageDraw.Draw(m).rounded_rectangle((0,0,w*2-1,h*2-1),r*2,fill=255)
    return np.asarray(m.resize((w,h),Image.LANCZOS))
def rounded(im, r):
    h,w = im.shape[:2]; return np.dstack([im, rmask(w,h,r)])
@lru_cache(None)
def shadow(w, h, r, s):
    a = cv2.copyMakeBorder(rmask(w,h,r), s*2,s*2,s*2,s*2, cv2.BORDER_CONSTANT); a = cv2.GaussianBlur(a,(0,0),s)
    o = np.zeros((*a.shape,4),np.uint8); o[...,3]=a; return o
@lru_cache(None)
def word(s, size, kind='n', color=WHITE, glow=None):
    probe = ImageDraw.Draw(Image.new('L',(8,8)))
    while True:
        c, l = font(kind,size); w = sum((c if 'А'<=q<='я' or q in 'Ёё' else l).getlength(q) for q in s)
        if w < 960: break
        size -= 4
    P = 70; im = Image.new('RGBA',(int(w)+2*P,int(size*1.3)+2*P)); m = Image.new('L',im.size)
    text(ImageDraw.Draw(m),(im.width/2,im.height/2),s,kind,size,255); m = np.asarray(m)
    if glow: g = np.clip(cv2.GaussianBlur(m,(0,0),22)*.9+cv2.GaussianBlur(m,(0,0),7)*.6,0,255); gc = glow
    else: g = cv2.GaussianBlur(m,(0,0),11)*.75; gc = (0,0,0)
    a = m/255.; ga = g/255.; al = a+ga*(1-a); o = np.zeros((*m.shape,4),np.float32)
    for i in range(3): o[...,i] = (color[2-i]*a+gc[2-i]*ga*(1-a))/np.maximum(al,1e-4)
    o[...,3] = al*255; return o.astype(np.uint8)
def say(dst, s, t, dur, cx, cy, size, **k):
    if not 0 <= t < dur: return
    p = out(t/.2); paste(dst, word(s,size,**k), cx, cy+(1-p)*40, .82+.18*back(t/.25), 0, min(p*1.4,1), (1-p)*50)

# ---------- медиа ----------
srcs = {}
def media(sh, key, t, w, h, zoom=1.):
    k, t0, sp, cx, cy, z = sh
    if key not in srcs: srcs[key] = Src(find(MEDIA,k), t0, sp)
    f = srcs[key].at(t); fh, fw = f.shape[:2]; s = max(w/fw,h/fh)*z*zoom
    x = min(max(cx*fw, w/s/2), fw-w/s/2); y = min(max(cy*fh, h/s/2), fh-h/s/2)
    return cv2.warpAffine(f, np.float32([[s,0,w/2-x*s],[0,s,h/2-y*s]]), (w,h),
        flags=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
@lru_cache(None)
def still(sh, w, h, art=False):
    im = media(sh, ('still',sh), 0, w, h)
    if art:                                                   # портрет «иллюстрацией» из нескольких цветов
        q = cv2.pyrMeanShiftFiltering(im, 9, 15); cv2.setRNGSeed(3)
        _, lab, c = cv2.kmeans(q.reshape(-1,3).astype(np.float32), 16, None, (3,12,1.), 2, cv2.KMEANS_PP_CENTERS)
        q = cv2.medianBlur(c[lab.ravel()].reshape(q.shape).astype(np.uint8), 5)
        im = cv2.addWeighted(q,.72,im,.28,0)
    return im

# ---------- сцены: t сек от начала, T длина, b длина бита ----------
def hero(t, T, b, d, i):
    im = media(S(NEON,cy=.5), 'hero', 0, W, H, 1.02+.05*t/T+.05*math.exp(-(t%(4*b))*7))
    g = np.linspace(1,0,H)[:,None,None]; im = (im*(1-.35*np.clip(g*3-2,0,1))).astype(np.uint8)
    say(im,'ЭТО',t-.0,2*b,W/2,250,150,kind='i',glow=(170,120,255)); say(im,'ЭТО Я',t-2*b,2*b,W/2,250,170,kind='i',glow=(170,120,255))
    say(im,'И ЭТО',t-4*b,9,W/2,190,120,glow=(255,255,255)); say(im,'ТОЖЕ Я',t-5*b,9,W/2,325,150,color=RED,glow=RED)
    for j,(x,y,r) in enumerate([(235,1500,9),(545,1590,-4),(850,1490,-10)]):
        u = t-(4+j*.75)*b
        if u>0:
            c = still(HEROES[j],300,360); px = max(1,int(34*(1-u/.3)))         # пикселизация при появлении
            if px>1: c = cv2.resize(cv2.resize(c,(300//px+1,360//px+1),interpolation=cv2.INTER_AREA),(300,360),interpolation=cv2.INTER_NEAREST)
            y += math.sin(t*2.2+j)*10; sc = back(u/.35)
            paste(im,shadow(300,360,14,22),x,y+18,sc,r,.8); paste(im,rounded(cv2.copyMakeBorder(c[10:-10,10:-10],10,10,10,10,cv2.BORDER_CONSTANT,value=(245,245,245)),14),x,y,sc,r+math.sin(t*1.6+j)*2)
    return im
def poster(t, T, b, d, i):
    c1, c2 = d['c']; PAPER=(239,236,226); im = Image.new('RGB',(W,H),PAPER); g = ImageDraw.Draw(im); L=(196,190,176)
    for y in (310,1600):
        g.line((130,y,950,y),fill=L,width=3)
        for x in (130,950): g.line((x-14,y,x+14,y),fill=c1,width=3); g.line((x,y-14,x,y+14),fill=c1,width=3)
        for x in range(230,950,103): g.line((x,y-20,x,y-8),fill=L,width=2)
    for y in range(350,1600,48): g.line((960,y,960+(26 if (y//48)%4 else 44),y),fill=L,width=2)
    text(g,(W/2,372),'АЛЬБОМ  /  ОДИН ЧЕЛОВЕК','mono',26,(110,104,96))
    text(g,(W/2,1550),'АЙЫПТАМА   ·   0%d — 03'%d['n'],'mono',26,(110,104,96))
    p = out(t/(T*.7)); y = 960                                   # провод слева и справа
    if d['n']>1: g.line((0,y+130,60,y+130,130,y,250,y),fill=c1,width=12,joint='curve'); g.ellipse((118,y-14,146,y+14),fill=PAPER,outline=c1,width=4)
    if p>.15 and d['n']<3: e=(p-.15)/.85; g.line((830,y,830+min(e*2,1)*110,y),fill=c1,width=8); e2=max(e*2-1,0); g.line((940,y,940+e2*150,y+e2*150),fill=c1,width=8)
    x0,x1 = 390,690; g.line((x0,1490,x1,1490),fill=L,width=4); q=(d['n']-1+p)/3; g.line((x0,1490,x0+(x1-x0)*q,1490),fill=c1,width=7)
    for k in range(4): x=x0+100*k; g.ellipse((x-8,1482,x+8,1498),fill=INK if k/3>q else c1)
    im = cv2.cvtColor(np.asarray(im),cv2.COLOR_RGB2BGR).copy()
    fr = Image.new('RGBA',(680,760)); g = ImageDraw.Draw(fr)
    g.rounded_rectangle((50,10,600,660),24,fill=c1); g.rounded_rectangle((66,26,630,680),24,fill=c2); g.rectangle((20,650,660,745),fill=c2)
    text(g,(60,698),'@ЭТО_Я','mono',26,(240,236,226),'lm')
    for k,c in enumerate([INK,c1,(236,170,90),(240,236,226)]): g.rectangle((470+k*42,684,498+k*42,712),fill=c)
    fr = bgra(fr).copy(); a = still(d['src'],500,560,True); fr[60:620,98:598,:3]=a; fr[60:620,98:598,3]=255
    for x,y,sx,sy in ((108,70,1,1),(588,70,-1,1),(108,610,1,-1),(588,610,-1,-1)):
        cv2.line(fr,(x,y),(x+sx*46,y),(255,255,255,255),5); cv2.line(fr,(x,y),(x,y+sy*46),(255,255,255,255),5)
    paste(im,shadow(560,640,24,26),W/2,1020,back(t/.4),0,.35)
    paste(im,fr,W/2,1010,back(t/.4)*(1+.03*t/T),math.sin(t*1.5)*.8)
    paste(im,title(d['title'],124),W/2,488+(1-out(t/.3))*60,1,0,out(t/.2))
    paste(im,title(d['sub'],30,'mono'),W/2,574,1,0,out((t-.12)/.3))
    return im
@lru_cache(None)
def title(s, size, kind='n'):
    im = Image.new('RGBA',(1000,int(size*1.6))); text(ImageDraw.Draw(im),(500,size*.8),s,kind,size,INK); return bgra(im)
@lru_cache(None)
def pill(name, sub, c, ava):
    im = Image.new('RGBA',(800,180)); g = ImageDraw.Draw(im)
    g.rounded_rectangle((0,0,179,179),46,fill=c); g.rounded_rectangle((200,8,799,171),42,fill=(255,255,255))
    text(g,(240,66),name,'interb',52,(18,18,20),'lm'); text(g,(240,128),sub,'inter',29,(110,110,118),'lm')
    o = bgra(im).copy(); a = rounded(still(ava,164,164),39); m=a[...,3:]/255.
    o[8:172,8:172,:3]=(o[8:172,8:172,:3]*(1-m)+a[...,:3]*m); return o
def cards(t, T, b, d, i):
    n=len(d['shots']); st=2*b; j=min(int(t/st),n-1); u=t-j*st; CW,CH=900,980
    def shot(k,tt): return media(d['shots'][k],(i,k),tt,CW,CH,1.03+.05*tt/st)
    c = shot(j,u); p = out(u/.24)
    if j and p<.985:                                            # прокрутка внутри карточки
        o = shot(j-1,u+st); s=int(CH*p); bl=int((1-p)*170)|1
        c = np.vstack([o[s:],c[:s]]); c = cv2.blur(c,(1,bl))
    s = cv2.resize(c,(68,121),interpolation=cv2.INTER_AREA); s = cv2.GaussianBlur(s,(0,0),4.5)
    bg = cv2.resize(s,(int(W*1.25),int(H*1.25)),interpolation=cv2.INTER_CUBIC); ox=int(135+100*math.sin(t*.8)); oy=int(240+150*math.cos(t*.6))
    im = (bg[oy:oy+H,ox:ox+W]*.62).astype(np.uint8)
    e=back(t/.45); r=math.sin(t*1.3)*1.1; pu=1+.018*math.exp(-u*9); y=1000+math.sin(t*1.9)*8
    paste(im,shadow(CW,CH,54,34),W/2,y+26,e*pu,r,.75); paste(im,rounded(c,54),W/2,y,e*pu,r)
    e2=back((t-.12)/.4)
    if t>.12: paste(im,shadow(800,170,44,20),W/2,y-CH/2-104,e2,-r*.7,.5); paste(im,pill(d['name'],d['sub'],d['c'],d['ava']),W/2,y-CH/2-116,e2,-r*.7)
    say(im,d['words'][j],u,st,W/2,1590,104)
    return im
def final(t, T, b, d, i):
    im = np.full((H,W,3),(14,10,12),np.uint8); z = 1.32-.32*out(t/1.3)
    cw,ch,g = 330,420,24
    for k in range(18):                                         # стена из всех кадров, колонки едут навстречу
        col=k%3; row=k//3; m=(k*7+row*3)%len(GRID); u=t-(k%5)*.05
        if u<=0: continue
        off=(1 if col%2 else -1)*(t*55)+(-120 if col%2 else 90)
        x=W/2+(col-1)*(cw+g)*z; y=H/2+((row-2.5)*(ch+g)+off)*z
        paste(im,rounded(media(GRID[m],('g',m),t,cw,ch),30),x,y,z*back(u/.4),0)
    dim=out((t-1.6*b)/.5); im=(im*(1-.66*dim)).astype(np.uint8)
    say(im,'ВСЁ ЭТО',t-2*b,99,W/2,830,150,kind='i',glow=(255,255,255)); say(im,'Я',t-4*b,99,W/2,1050,330,color=RED,glow=RED)
    return (im*min(1,max(0,(T-t-1/FPS)/.7))).astype(np.uint8)
KIND = dict(hero=hero,poster=poster,cards=cards,final=final)

def compose(t, off, b):
    st=[0]; q=0
    for s in SCENES[:-1]: q+=s[0]; st.append(off+q*b)
    st.append(DUR); i=max(k for k in range(len(SCENES)) if st[k]<=t+1e-6); u=t-st[i]; left=st[i+1]-t
    im=KIND[SCENES[i][1]](u,st[i+1]-st[i],b,SCENES[i][2],i); I,O=.24,.12
    v=0                                                          # смаз-перелёт между сценами
    if i and u<I: q=1-out(u/I); v=q; dy=H*.30*q
    elif i<len(SCENES)-1 and left<O: q=(1-left/O)**2; v=q; dy=-H*.22*q
    if v>.01:
        ax = 0 if SCENES[i][1]=='poster' else 1; k=int(260*v)|1
        M=np.float32([[1,0,dy if ax==0 else 0],[0,1,dy if ax else 0]])
        im=cv2.warpAffine(im,M,(W,H),borderMode=cv2.BORDER_REFLECT); im=cv2.blur(im,(1,k) if ax else (k,1))
    return im

def setup(media_dir, tmp):
    global MEDIA, TMP; MEDIA, TMP = media_dir, tmp; cv2.setNumThreads(1)
def work(job):
    a,z,o,m,tmp,off,b=job; setup(m,tmp)
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709',
        '-c:v','libx264','-preset','veryfast','-crf','19','-threads','1','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',o],stdin=subprocess.PIPE)
    for n in range(a,z): p.stdin.write(compose(n/FPS,off,b).tobytes())
    p.stdin.close(); assert p.wait()==0; return o
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('media'); ap.add_argument('song'); ap.add_argument('out'); ap.add_argument('--stills'); A=ap.parse_args()
    bpm,off=analyse(load_song(A.song,0)); b=60/bpm; print(f'{bpm:.1f} BPM, первый бит {off:.2f}с')
    with tempfile.TemporaryDirectory() as T:
        from fontTools.ttLib import TTFont
        for s in ('cyrillic','latin'):
            for k in ('normal','italic'): f=TTFont(f'{HERE}/fonts/montserrat-{s}-900-{k}.woff2'); f.flavor=None; f.save(f'{T}/{s}-{k}.ttf')
        if A.stills:
            setup(A.media,T); fs=[]
            for t in map(float,A.stills.split(',')): srcs.clear(); fs.append(cv2.resize(compose(t,off,b),(324,576),interpolation=cv2.INTER_AREA))
            k=8; fs+= [np.zeros_like(fs[0])]*(-len(fs)%k); cv2.imwrite(A.out,np.vstack([np.hstack(fs[i:i+k]) for i in range(0,len(fs),k)])); raise SystemExit
        N=round(DUR*FPS); k=os.cpu_count(); P=k*3; c=[N*i//P for i in range(P+1)]
        with ProcessPoolExecutor(k,max_tasks_per_child=1) as ex: parts=list(ex.map(work,[(c[i],c[i+1],f'{T}/{i}.mp4',A.media,T,off,b) for i in range(P)]))
        open(T+'/l','w').write(''.join(f"file '{q}'\n" for q in parts))
        subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',T+'/l','-i',A.song,'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k',
            '-t',str(N/FPS),'-movflags','+faststart',A.out],check=True)
