"""Монтажный лист: (начало, конец, функция). c — холст, t — время песни."""
from kit import *
def bgroom(c,n,i,mode='film',dim=.62,blur=7,s=1.62,x=540): put(c,room(n,i,mode,dim,blur),cam(n,i,x,520,s))
def man(c,n,i,x,y,s,mode='film',shadow=None,out=None,grow=0,sh2=(16,6)):
    m=cam(n,i,x,y,s,cover=False)
    if shadow is not None: put(c,mask(n,i,shadow,grow),skia.Matrix.Translate(*sh2).preConcat(m))
    if out is not None: put(c,mask(n,i,out,5),m)
    put(c,cut(n,i,mode),m); return m
def photo(c,n,i,x,y,w,h,rot,mode='film',s=.62,bord=14,col=WHT,hy=.42,sh=True):
    """Бумажная карточка с живым видео внутри."""
    c.save(); c.translate(x,y); c.rotate(rot)
    if sh: c.drawRect(skia.Rect.MakeXYWH(-w/2-bord+12,-h/2-bord+18,w+2*bord,h+2*bord),P(BLK,a=.55,blur=14))
    c.drawRect(skia.Rect.MakeXYWH(-w/2-bord,-h/2-bord,w+2*bord,h+2*bord),P(col)); r=skia.Rect.MakeXYWH(-w/2,-h/2,w,h); c.clipRect(r)
    s=max(s,w/1280,h/960); px,py=HEAD[n][i]; tx=min(-w/2,max(w/2-1280*s,-px*s)); ty=min(-h/2,max(h/2-960*s,(hy-.5)*h-py*s)); m=skia.Matrix(); m.setScaleTranslate(s,s,tx,ty)
    c.concat(m); c.drawImage(room(n,i,mode,1.,0),0,0,SAMP); c.restore()
def push(t,a,b,k=.06): return 1+k*(t-a)/(b-a)

# ======================= ПРИПЕВ 1: цвет, летающие буквы =======================
def s0(c,t):                                               # Таң қалдым
    i=int(t*30); u=t; put(c,room(3,i,'bw',.42,9),cam(3,i,540,520,1.75*push(t,0,1.9,.08)))
    aster(c,545,560,560*back(u/.45,1.3),YEL,rot=u*38-20)
    man(c,3,i,540,700,1.62*push(t,0,1.9,.1),'bw',shadow=BLK,sh2=(10,8))
    word(c,t,'Таң',.06,330,330,w=470,font='Caveat',rot=-6,sh=5,anim='pop'); word(c,t,'қалдым',.72,540,1270,w=900,col=YEL,line=14)
    blob(c,eo((t-1.7)/.16,2),BLU,3)
def s1(c,t):                                               # деген сөз жетпейді
    i=idx(2,t); bgroom(c,2,i); star(c,640,610,eo((t-2.05)/.25)*560,RED,9,4,t*.25)
    word(c,t,'деген',1.95,250,190,w=330,font='Caveat',rot=-5,sh=4); word(c,t,'сөз',2.24,560,530,w=860,col=YEL,line=12,seed=2)
    man(c,2,i,600,690,1.52*push(t,1.8,4.4,.03),shadow=BLK,sh2=(8,8)); word(c,t,'жетпейді',2.72,540,1370,w=900,sh=6,off=3.72)
def s2(c,t):                                               # Себебі
    i=idx(1,t); c.drawImage(paper(0xFFF2D21C,.12,5),0,0); word(c,t,'Себебі',4.5,540,470,w=940,col=BLK,wob=2,seed=1,off=5.25)
    man(c,1,i,540,840+60*(1-eo((t-4.38)/.3)),1.55*push(t,4.38,5.6),'bw',shadow=WHT,grow=7,sh2=(0,0)); aster(c,930,1230,120*back((t-4.75)/.25),RED,t*60); aster(c,120,800,80*back((t-4.9)/.25),BLU,-t*60)
def s3(c,t):                                               # Тоқтатпасаң дер кезінде
    i=idx(4,t); bgroom(c,4,i,dim=.5); q=eo((t-5.62)/.3); star(c,600,640,q*760,BLU,8,11,-t*.2); star(c,560,650,q*640,RED,8,5,t*.25)
    word(c,t,'Тоқтатпасаң',5.72,540,275,w=1000,col=YEL,line=12); man(c,4,i,580,690,1.55*push(t,5.6,7.6),shadow=BLK,sh2=(8,8))
    word(c,t,'дер',6.66,190,1230,w=250,font='Caveat',rot=-5,sh=4,anim='pop'); word(c,t,'кезінде',6.95,600,1385,w=800,sh=6)
def s4(c,t):                                               # Мен де есімді білмей кетем
    i=idx(3,t); put(c,room(3,i,'bw',.3,12),cam(3,i,540,520,1.7)); G=180
    cells=[(0,1,0),(0,2,1),(1,2,0),(5,0,0),(4,0,2),(5,1,0),(5,4,0),(0,5,3),(1,5,0),(5,5,0),(0,6,0),(5,6,4),(4,6,0)]
    for k,(x,y,m) in enumerate(cells):
        if t<7.6+k*.05: continue
        r=skia.Rect.MakeXYWH(x*G,y*G+90,G,G)
        if m: c.save(); c.clipRect(r); n=m; j=idx(n,t); s=.62; h=HEAD[n][j]; mm=skia.Matrix(); mm.setScaleTranslate(s,s,x*G+G/2-h[0]*s,y*G+90+G*.5-h[1]*s); c.concat(mm); c.drawImage(room(n,j,('film','pink','film','green')[m-1],1.,0),0,0,SAMP); c.restore()
        else: c.drawRect(r,P(0xFFB3060D))
        c.drawRect(r,P(WHT,stroke=5))
    word(c,t,'Мен',7.74,300,210,w=230,font='Caveat',sh=4,anim='pop'); word(c,t,'де',8.22,520,210,w=130,font='Caveat',sh=4,anim='pop',seed=2)
    word(c,t,'есімді',8.42,540,520,w=980,col=YEL,line=12); man(c,3,i,540,760,1.62*push(t,7.6,9.96),'bw',shadow=BLK,sh2=(8,8))
    word(c,t,'білмей',8.95,430,1215,w=700,sh=6); word(c,t,'кетем',9.62,720,1370,w=430,font='Caveat',col=YEL,rot=-4,sh=4)
def s5(c,t):                                               # Бұл сезімді еш сезімге
    i=idx(1,t); bgroom(c,1,i); aster(c,560,650,640*back((t-9.98)/.35,1),RED,t*22)
    word(c,t,'Бұл',10.12,210,230,w=240,font='Caveat',rot=-5,sh=4,anim='pop'); word(c,t,'сезімді',10.66,540,430,w=1000,col=YEL,line=12,rot=-3)
    man(c,1,i,560,690,1.52*push(t,9.96,12.3,.03),shadow=BLK,sh2=(8,8)); word(c,t,'еш',11.36,170,1210,w=170,font='Caveat',rot=-6,sh=4,anim='pop'); word(c,t,'сезімге',11.66,600,1380,w=840,sh=6)
    blob(c,eo((t-12.18)/.15,2),YEL,8)
def s6(c,t):                                               # Теңеуге де келмейді екен
    i=idx(4,t); bgroom(c,4,i,dim=.55,s=1.7); q=eo((t-12.4)/.3); c.save(); c.rotate(-2,540,700); c.drawRect(skia.Rect.MakeXYWH(110,1060-940*q,860,940*q),P(BLU)); c.restore()
    word(c,t,'Теңеуге де',12.52,540,290,w=780,col=WHT,rot=-2,anim='drop'); man(c,4,i,560,700,1.52*push(t,12.33,14.7),shadow=BLK,sh2=(8,8))
    word(c,t,'келмейді',13.68,540,1180,w=960,col=YEL,line=12); word(c,t,'екен',14.5,760,1345,w=340,font='Caveat',rot=-5,sh=4,anim='pop')
def s7(c,t):                                               # Суретіңнен көзімді алмай
    c.drawImage(paper(0xFF8E1410,.5,9),0,0); i=idx(2,t); q=eo((t-14.71)/.4); R=[(1,190,250,-14,'bw',.1),(3,890,1180,11,'bw',.25),(4,905,300,9,'pink',.4),(1,170,1180,-8,'green',.55)]
    for n,x,y,r,m,d in R:
        z=eo((t-14.75-d)/.35)
        if z>0: photo(c,n,idx(n,t),x+(x-540)*(1-z)*2,y+(y-700)*(1-z)*2,300,380,r+40*(1-z),m,s=.5)
    photo(c,2,i,540,680+900*(1-q),640,820,2.5-9*(1-q)+math.sin(t*1.6),'film',s=1.02*push(t,14.7,17.1,.14),bord=24,hy=.45)
    word(c,t,'Суретіңнен',15.0,540,235,w=940,col=YEL,line=12); word(c,t,'көзімді',16.08,540,1235,w=900,line=12); word(c,t,'алмай',16.84,720,1385,w=420,font='Caveat',col=YEL,rot=-4,sh=5)
    arrow(c,t,16.2,[(130,1010),(60,820),(150,700),(270,690)])
def s8(c,t):                                               # Күнде осылай өзімді алдаймын
    i=idx(3,t); c.drawImage(paper(0xFF0A1EC8,.16,12),0,0); word(c,t,'Күнде',17.3,330,210,w=440,font='Caveat',rot=-4); word(c,t,'осылай',17.84,620,420,w=820,col=YEL,line=12)
    for k,(dx,col,d) in enumerate([(-330,'red',.72),(330,'pink',.45),(0,'film',0)]):
        q=eo((t-17.12-d)/.35)
        if q<=0: continue
        j=max(0,i-int(d*14)); m=skia.Matrix(); hx,hy=HEAD[3][j]; s=1.45 if dx else 1.6; m.setScaleTranslate(s,s,540+dx*q-hx*s,(730 if dx else 800)+(1-q)*200-hy*s)
        put(c,mask(3,j,WHT,7),m); put(c,cut(3,j,col),m)
    word(c,t,'өзімді',18.42,540,1200,w=760,sh=6); word(c,t,'алдаймын',19.14,540,1365,w=820,col=YEL,line=12,off=19.62)
def s9(c,t):                                               # Табайықшы ау бір амалын
    i=idx(4,t); bgroom(c,4,i,dim=.5); star(c,560,640,eo((t-19.75)/.3)*680,YEL,11,21,t*.3,inner=.55)
    word(c,t,'Табайықшы',19.84,540,255,w=990,col=WHT,line=14); man(c,4,i,590,700,1.56*push(t,19.7,21.8),shadow=BLK,sh2=(8,8))
    word(c,t,'ау',20.66,170,1120,w=170,font='Caveat',sh=4,anim='pop'); word(c,t,'бір',20.86,330,1200,w=210,font='Caveat',sh=4,anim='pop'); word(c,t,'амалын',21.12,600,1345,w=800,col=YEL,line=12)
    arrow(c,t,20.3,[(90,880),(20,700),(60,560),(190,500)],col=RED,w=14)
def s10(c,t):                                              # Бара жатыр төзім қалмай -> дроп
    i=idx(1,t); k=(t-21.83)/2.69; bgroom(c,1,i,'film' if t<23.1 else 'red',dim=.55-.2*k); s=1.52+.22*k*k
    if t>=23.1: star(c,540,640,300+700*k*k,RED,13,int(t*12),t,inner=.6)
    word(c,t,'Бара',22.02,270,230,w=330,font='Caveat',rot=-4,sh=4); word(c,t,'жатыр',22.5,600,420,w=800,col=YEL,line=12); sh=10*k*k
    man(c,1,i,550+sh*math.sin(t*90),690,s,'film' if t<23.1 else 'bw',shadow=RED if t>=23.1 else BLK); word(c,t,'төзім',23.14,540,1215,w=700,wob=1+5*k); word(c,t,'қалмай',23.74,540,1390,w=820,col=YEL,line=12,wob=1+6*k)

# ======================= ПРИПЕВ 2 (после дропа): ч/б + красный =======================
def stage(c,t,n,i,seed=3): c.drawImage(fog(seed),0,0); c.drawImage(room(n,i,'bw',.5,5),cam(n,i,540,520,1.6).getTranslateX(),0,SAMP,P(WHT,a=.0))
def tower(c,t,txt,on,y0,y1,w=1000,col=RED,x=540):
    """Сверхвысокие буквы во всю высоту, за спиной."""
    f,size,*_=layout(txt,'Oswald',w); sy=(y1-y0)/(size*.82); q=eo((t-on+.1)/.22)
    if q<=0: return
    c.save(); c.translate(x,y1); c.scale(1,sy*q); f,size,tot,cx,ad=layout(txt,'Oswald',w)
    for i,ch in enumerate(txt): c.drawString(ch,cx[i]-tot/2-ad[i]/2,0,f,P(col))
    c.restore()
def d0(c,t):
    i=idx(1,t,1); stage(c,t,1,i); tower(c,t,'ТОҚТАТ',24.5,70,700); tower(c,t,'ПАСАҢ',24.95,740,1400); s=1.55*(1+.05*pulse(t))
    man(c,1,i,540,660,s,'bw',shadow=RED,sh2=(22,4)); shards(c,t,540,700,440,520,seed=1)
    word(c,t,'дер кезінде',25.5,540,1260,w=860,font='Lobster',sh=8,rot=-4,anim='pop')
def d1(c,t):
    i=idx(3,t,1); c.clear(BLK); xs(c,60,60,78,int(t/BEAT),cols=14,rows=6,dens=.45)
    for k,(y,a,b) in enumerate([(300,RED,BLK),(560,BLK,RED),(820,RED,BLK),(1290,WHT,BLK)]):
        q=eo((t-26.46-k*.06)/.25); c.save(); c.translate((1-q)*(1300 if k%2 else -1300),0)
        if k<3: band(c,t,y,235,a,'МЕН ДЕ ЕСІМДІ',b,ph=k*1.3,sp=240*(1 if k%2 else -1),rot=-3)
        c.restore()
    man(c,3,i,540,760,1.62*(1+.05*pulse(t)),'bw',shadow=WHT,sh2=(34,-6)); q=eo((t-27.5)/.25); c.save(); c.translate((1-q)*-1300,0); band(c,t,1290,196,WHT,'БІЛМЕЙ КЕТЕМ',BLK,rot=-3,sp=-.01); c.restore()
def d2(c,t):
    i=idx(2,t,1); stage(c,t,2,i,8); word(c,t,'Бұл',28.96,210,190,w=250,font='Lobster',anim='pop',rot=-4); word(c,t,'сезімді',29.48,540,470,w=1000,font='Caveat',col=RED,anim='pop',rot=-5,line=0,wob=2)
    man(c,2,i,600,690,1.52*(1+.04*pulse(t)),'bw',shadow=RED,sh2=(-20,4)); shards(c,t,560,720,430,500,seed=2,n=6); word(c,t,'еш',30.12,150,1190,w=190,font='Lobster',anim='pop',sh=6); word(c,t,'СЕЗІМГЕ',30.46,600,1400,w=800,font='Oswald',col=WHT,anim='drop',sh=8)
def d3(c,t):
    c.clear(BLK); xs(c,80,380,84,int(t/BEAT)+40,cols=12,rows=9,dens=.35)
    for k,y in enumerate((270,720,1170,1620)):
        y2=(y-(t-31.17)*70); band(c,t,y2,330,BLK&0xFFFFFF,'ТЕҢЕУГЕ ДЕ' if t<32.42 else 'КЕЛМЕЙДІ',RED,amp=0,sp=300*(1 if k%2 else -1))
    for n,x,y,r,m,on in [(3,300,470,-5,'pink',31.25),(4,790,900,4,'green',31.8),(1,300,1130,3,'bw',32.45)]:
        z=eo((t-on)/.25)
        if z>0: photo(c,n,idx(n,t,1),x+(x-540)*3*(1-z),y-(t-31.17)*22,420,540,r,m,s=.72*(1+.06*pulse(t)),bord=14)
    word(c,t,'екен',33.05,780,1330,w=420,font='Lobster',anim='pop',sh=8,rot=-5)
def d4(c,t):
    i=idx(4,t,1); s=1.8*push(t,33.54,35.9,.12)*(1+.03*pulse(t)); m=cam(4,i,540,600,s); put(c,room(4,i,'bw',.25,6),m); put(c,mask(4,i,RED),skia.Matrix.Translate(24,4).preConcat(m)); put(c,cut(4,i,'bw'),m)
    shards(c,t,540,640,470,560,seed=4,n=8); word(c,t,'СУРЕТІҢНЕН',33.74,540,215,w=1000,font='Oswald',col=RED,anim='drop'); word(c,t,'көзімді',34.84,430,1240,w=700,font='Lobster',anim='pop',sh=10,rot=-4); word(c,t,'алмай',35.56,780,1385,w=480,font='Lobster',anim='pop',sh=10,rot=-4)
def d5(c,t):
    b=int((t-PH)/BEAT); n=(1,4,2,3,1)[b%5]; i=idx(n,t,1); A,B=((RED,BLK),(BLK,RED),(WHT,RED))[b%3]; c.clear(A)
    for k in range(5): band(c,t,150+k*290,145,B,'КҮНДЕ ОСЫЛАЙ',A,amp=34,ph=k,sp=260*(1 if k%2 else -1),rot=4)
    man(c,n,i,540,660,1.53*(1+.05*pulse(t)),'bw',shadow=BLK if A!=BLK else WHT,sh2=(34,-4)); word(c,t,'өзімді',37.2,540,1190,w=600,font='Lobster',anim='pop',sh=10,rot=-4)
    if t>37.9: c.save(); c.translate((1-eo((t-37.9)/.18))*-1200,0); c.rotate(-3,540,1320); c.drawRect(skia.Rect.MakeXYWH(-60,1220,1200,190),P(WHT if A!=WHT else BLK)); c.restore(); word(c,t,'АЛДАЙМЫН',37.98,540,1385,w=860,font='Oswald',col=BLK if A!=WHT else WHT,rot=-3,anim='pop')
def d6(c,t):
    i=idx(3,t,1); c.drawImage(paper(0xFFC8060E,.2,30),0,0); xs(c,70,900,84,int(t/BEAT)+90,col=BLK,cols=13,rows=6,dens=.4); tower(c,t,'ТАБАЙЫҚШЫ',38.55,90,760,w=1030,col=BLK)
    man(c,3,i,540,780,1.6*(1+.05*pulse(t)),'bw',shadow=WHT,sh2=(30,-6)); word(c,t,'ау бір',39.5,300,1170,w=430,font='Lobster',anim='pop',sh=8,rot=-4); word(c,t,'АМАЛЫН',39.96,540,1390,w=940,font='Oswald',anim='drop',sh=10)
def d7(c,t):
    if t<41.82:
        i=idx(2,t,1); stage(c,t,2,i,5); man(c,2,i,560,670,1.52*(1+.04*pulse(t)),'bw',shadow=RED,sh2=(22,4)); shards(c,t,540,700,430,520,seed=7); word(c,t,'бара',40.84,290,250,w=400,font='Lobster',anim='pop',sh=8,rot=-5); word(c,t,'ЖАТЫР',41.26,540,1395,w=800,font='Oswald',col=RED,anim='drop')
    else:
        i=idx(1,t,1); stage(c,t,1,i,6); tower(c,t,'ТӨЗІМ',41.86,70,1380,w=1020); man(c,1,i,540,660,1.53*(1+.05*pulse(t)),'bw',shadow=RED,sh2=(24,4)); shards(c,t,540,700,450,560,seed=9); word(c,t,'қалмай',42.52,540,1270,w=860,font='Lobster',anim='pop',sh=10,rot=-4)
CUTS=[(1,.2,'RB'),(4,15.3,'BW'),(2,3.1,'FG'),(3,12.2,'RB'),(1,6.2,'WR'),(3,8.9,'BW'),(2,10.7,'RB')]
def d8(c,t):                                               # проигрыш: смена кадра в каждую долю
    b=min(6,int((t-43.36)/BEAT)); u=t-43.36-b*BEAT; n,t0,m=CUTS[b]; i=int(min(len(HEAD[n])-1,(t0+u)*30))
    if m=='RB': c.drawImage(paper(0xFFC8060E,.2,30),0,0); xs(c,70,110,84,b,col=BLK,cols=13,rows=16,dens=.3); sh=WHT
    elif m=='FG': c.drawImage(fog(8),0,0); sh=RED
    elif m=='WR': c.drawImage(paper(0xFFEDEDED,.1,31),0,0); [band(c,t,220+k*330,160,RED,'ТОҚТАТПАСАҢ',WHT,amp=30,ph=k,sp=300*(1 if k%2 else -1),rot=-5) for k in range(4)]; sh=BLK
    else: c.clear(BLK); [band(c,t,220+k*330,240,BLK,'ТӨЗІМ ҚАЛМАЙ',RED if k%2 else WHT,amp=20,ph=k,sp=300*(1 if k%2 else -1)) for k in range(4)]; sh=RED
    man(c,n,i,540,740,1.56+.16*eo(u/.5),'bw',shadow=sh,sh2=(30,-4))
    if b in(0,2,3,6): shards(c,t,540,700,450,540,seed=b+20,col=RED if sh==RED else BLK,n=8)
def d9(c,t):                                               # финальный постер
    i=int(.1*30); c.drawImage(fog(4,hi=170),0,0); tower(c,t,'ТӨЗІМ',47.2,90,1240,w=1000); man(c,3,i,540,640,1.52*push(t,47.1,49.5,.05),'bw',shadow=RED,sh2=(24,4))
    if t<47.9: shards(c,t,540,700,460,560,seed=33)
    word(c,t,'қалмай',47.66,540,1215,w=860,font='Lobster',anim='pop',sh=12,rot=-4,wob=.6)
    if t>47.95:
        c.drawRect(skia.Rect.MakeXYWH(0,1290,W,150),P(BLK,a=.6,blur=30)); word(c,t,'Тоқтатпасаң',48.0,190,1375,w=230,anim='fade',wob=0); word(c,t,'музыка: beckth',48.1,870,1375,w=290,anim='fade',wob=0)
SC=[(0,1.85,s0),(1.85,4.38,s1),(4.38,5.58,s2),(5.58,7.62,s3),(7.62,9.96,s4),(9.96,12.33,s5),(12.33,14.71,s6),(14.71,17.12,s7),(17.12,19.71,s8),(19.71,21.83,s9),(21.83,24.53,s10),
    (24.53,26.46,d0),(26.46,28.79,d1),(28.79,31.17,d2),(31.17,33.54,d3),(33.54,35.92,d4),(35.92,38.5,d5),(38.5,40.62,d6),(40.62,43.36,d7),(43.36,47.1,d8),(47.1,49.6,d9)]
DUR=49.46
def render(k):
    t=k/FPS+1e-4; a,b,f=next(s for s in SC if s[0]<=t<s[1]); u=t-a; n=SC.index((a,b,f)); sf=skia.Surface(W,H); c=sf.getCanvas(); c.clear(BLK); z=1+.10*(1-eo(u/.25)) if n else 1
    c.translate(W/2,H/2); c.scale(z,z); c.translate(-W/2,-H/2); f(c,t); c.resetMatrix(); o={}
    if f is s1: blob(c,1-eo(u/.25,2)*1.2,BLU,3)
    if f is s6: blob(c,1-eo(u/.25,2)*1.2,YEL,8)
    im=sf.toarray(colorType=skia.kRGBA_8888_ColorType)[...,:3].copy(); p2=t>=24.53
    if 0<n and u<.1 and f not in(s1,s6): o=dict(blur=90*(1-u/.1),ang=(0,90,35)[n%3])
    if b-t<.07 and n not in(0,5,10,20) : o=dict(blur=60,ang=(0,90,35)[(n+1)%3])
    if f is s10 and t>24.2: o=dict(inv=int(t>24.37),zoom=.25*(t-24.2)/.33)
    if f is d0 and u<.3: o=dict(zoom=.5*(1-u/.3),flash=.9*(1-u/.2) if u<.2 else 0)
    if p2 and f not in(d0,d9) and .1<=u<.17: o=dict(edge=1)
    if f is d7 and 41.82<=t<42.0: o=dict(zoom=.5*(1-(t-41.82)/.18))
    if f is d8 and (t-43.36)%BEAT<.07: o=dict(blur=50,ang=(0,90)[int((t-43.36)/BEAT)%2])
    if f is d9 and u<.25: o=dict(zoom=.5*(1-u/.25))
    if t>48.9: o['fade']=cl((t-48.9)/.5)
    return post(im,t,bw=1. if p2 else 0,grain=10 if p2 else 6,**o)
