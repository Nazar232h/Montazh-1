"""python3 captions.py <рабочая папка> <чистые кадры> <выход> <all | n,n> [доли/номер] — динамика и титры по словам песни.
Каждое слово стоит на своём времени (выравнивание по отделённому вокалу). Правка текста — CH, V1, V2."""
import sys,os;sys.dont_write_bytecode=True;os.environ['NOTEXT']='1'
from fx import *
LEAD=.07;U=1.7772                           # слово появляется чуть раньше звука; круг припева, с
G=[]                                        # (начало, конец, [строка=[(t,слово,шрифт,кегль,цвет)]])
for s,n in((1.76,8),(45.32,8),(80.90,8)):   # время первого «AITSHY»
    for k in range(n):
        a=s+U*k;c='pyr'[k%3];G.append((a-1.04,a+.74,[[(a-1.04,'BIZ','mi',122,'w'),(a-.91,'JARA','mi',122,'w'),(a-.66,'ALAMYZ','mi',122,'w')],[(a,'AITSHY','ma',90,c),(a+.16,'MAGAN','ma',90,c),(a+.41,'Why not?','gv',172,'r' if c!='r' else 'w')]]))
V1=[(19.1,[[(15.74,'Барады','gv',200,'w'),(16.40,'жыл','gv',200,'w')],[(16.62,'қосылып','ma',84,'w'),(17.26,'жылға','ma',84,'w'),(17.94,'[тағы]','mi',110,'r')]]),
 (22.4,[[(19.32,'Жүрегің','bs',165,'w'),(19.96,'жазған','bs',165,'w')],[(20.46,'үнді','ma',92,'w'),(20.84,'[тыңдатады]','mi',112,'r')]]),
 (24.36,[[(22.53,'Еске','gv',210,'w'),(22.97,'алумен','gv',210,'w')],[(23.53,'көк','mi',112,'y'),(23.81,'аспаннан','mi',112,'y')]]),
 (25.95,[[(24.43,'жас','bs',180,'w')],[(24.67,'[төгілген]','mi',125,'r')]]),
 (27.52,[[(26.03,'Кетсе','bs',170,'w'),(26.60,'де','bs',170,'w'),(26.73,'өшіп','bs',170,'w')],[(27.07,'көзден','mi',120,'y')]]),
 (29.5,[[(27.59,'еш','ma',110,'w'),(27.75,'кетпес','ma',110,'w')],[(28.23,'[көңілден]','mi',130,'r')]]),
 (31.9,[[(29.99,'Мен','gv',200,'w'),(30.19,'бала','gv',200,'w'),(30.43,'едім','gv',200,'w')],[(30.65,'[кішкентай]','mi',125,'r')]]),
 (33.74,[[(31.97,'Көңілім','bs',180,'w')],[(32.41,'түскен','mi',112,'y'),(32.83,'сайын','mi',112,'y')]]),
 (35.1,[[(33.81,'Еріксіз','gv',200,'w'),(34.23,'есіме','gv',200,'w')],[(34.51,'алып','ma',92,'w'),(34.65,'[босаймын]','mi',112,'r')]]),
 (37.3,[[(35.17,'ағаммен','bs',165,'w'),(35.55,'кезімді','bs',165,'w')],[(36.07,'[ішкен','mi',125,'r'),(36.43,'шай]','mi',125,'r')]]),
 (38.57,[[(37.38,'Ер','gv',240,'w'),(37.50,'жетіп','gv',240,'w')],[(37.72,'[қалыппыз]','mi',125,'r')]]),
 (40.43,[[(38.64,'Кешегі','ma',98,'w'),(39.06,'жаңалық','ma',98,'w')],[(39.56,'[қалыпты','mi',118,'y'),(40.04,'іс]','mi',118,'y')]]),
 (41.71,[[(40.50,'Үмітіңді','bs',155,'w'),(40.92,'ақтауға','bs',155,'w')],[(41.32,'[тоқтаусыз]','mi',118,'r')]]),
 (42.57,[[(41.78,'келемін','gv',220,'w')],[(42.22,'[тырысып]','mi',122,'y')]]),
 (44.2,[[(42.64,'Сөз','bs',180,'w'),(42.88,'айтып','bs',180,'w')],[(43.14,'[іспен','mi',128,'r'),(43.52,'сай]','mi',128,'r')]])]
V2=[(60.37,[[(59.32,'SOL','bs',165,'w'),(59.56,'QOLDA','bs',165,'w')],[(59.88,'[KASTET]','mi',140,'y')]]),
 (61.7,[[(60.44,'JESTKII','ma',110,'w')],[(60.78,'[CONTENT]','mi',140,'r')]]),(63.04,[[(61.78,'SOSKA','bs',170,'w')],[(62.10,'[BANKET]','mi',140,'y')]]),
 (64.84,[[(63.11,'ПАЧКА-','mi',138,'w'),(63.55,'ПАЧКА','mi',138,'r')]]),(65.5,[[(64.91,'QATSHY','bs',180,'w')],[(65.20,'QATSHY','mi',130,'r')]]),(66.6,[[(65.57,'DAKE','mi',145,'w'),(66.01,'DAKE','mi',145,'y')]]),
 (68.38,[[(66.69,'Tamyrdaǵy','gv',210,'w')],[(67.23,'[QANYM]','mi',118,'r'),(67.57,'+ QARATER','mi',118,'w')]]),(69.32,[[(68.45,'Jyltyraqqa','gv',210,'w')],[(68.87,'[BÁRIBIR]','mi',128,'y')]]),
 (70.66,[[(69.39,'ÁRI','bs',170,'w'),(69.58,'QARAI','bs',170,'w')],[(69.79,'[BARA','mi',128,'r'),(70.01,'BER]','mi',128,'r')]]),(71.96,[[(70.73,'ÁRI','bs',170,'w'),(70.92,'QARAI','bs',170,'w')],[(71.13,'[BARA','mi',128,'y'),(71.35,'BER]','mi',128,'y')]]),
 (73.29,[[(72.03,'TÚRIŃ','ma',100,'w'),(72.35,'QURYSYN','ma',100,'w')],[(72.68,'[QARABET]','mi',132,'r')]]),(74.28,[[(73.36,'BÁRIŃ','ma',100,'w'),(73.70,'TÚRIŃ','ma',100,'w')],[(74.00,'[BIRYŃǴAI]','mi',128,'y')]]),(75.05,[[(74.32,'Ai!','gv',330,'r')]]),
 (76.2,[[(75.12,'SÚMIREI','bs',175,'w')],[(75.84,'[ÚIGE','mi',128,'r'),(76.02,'QAIT]','mi',128,'r')]]),(76.95,[[(76.24,'SUMYRAI','mi',150,'w')]]),(79.8,[[(77.42,'Darkhan','gv',240,'w')],[(78.25,'[JUZZ]','mi',150,'r')]])]
for e,R in V1+V2:G.append((min(w[0] for r in R for w in r),e,R))
COL=dict(w=CR,r=RO,p=PK,y=PY);LCOL=dict(w=DB,r=DR,p=DR,y=DR)
def rows(R):
    """строки -> [(t,слово,шрифт,кегль,x,строка,цвет)]; длинная строка ужимается под ширину кадра"""
    o=[]
    for i,r in enumerate(R):
        f=1.
        for _ in range(3):
            x=0;L=[]
            for t,w,k,s,c in r:s=int(s*f);L.append((t,w,k,s,x,i,c));x+=glyphs(w,k,s)[0].shape[1]-16+(0 if w.endswith('-') else int(s*(.12 if k=='gv' else .30)))
            if x<1215:break
            f*=1200/x
        o+=L
    return o
def light(t):
    x=active(t);c=next((c for c in CUTS if c[1]-.02<=t<c[2]-.02),None);return (c is not None and c[0]=='card') or (x is not None and x[0]=='slice')
SHADE=(1-.50*np.clip((yy-H*.62)/(H*.22),0,1)**1.3)[...,None].astype(np.float32)   # мягкое затемнение под текстом
def full_bleed(im):return np.clip(cv2.resize(im[63:1011,88:1352],(W,H),interpolation=cv2.INTER_CUBIC).astype(np.float32),0,255)   # фото на весь кадр, без полей
def remap(g):
    """склейки исходника сдвигаются на ближайшие полдоли (не больше 3 кадров)"""
    for h in HARD:
        f=2*int(np.ceil(h*12-1e-6));s=int(round(snap(h)*24))
        if h>0 and f<=g<s:return f-1
        if h>0 and s<=g<f:return f
    return g
def caption(im,t):
    lt=light(t);top=False;fade=max(0,min(1,(DUR/24-t)/.2));t2=t+LEAD
    for a,b,R in G:
        if not a<=t2<b:continue
        L=rows(R);one=len(R)==1;Y=175 if top else 865
        if lt and not top:   # светлая обводка-наклейка: титр читается и на бумаге, и на тёмной одежде
            for w0,x,k,s,dx,ln,c in L:
                for q in range(10):word(im,x,k,s,105+dx+6*np.cos(q*.628),Y+(ln if not one else .6)*128+6*np.sin(q*.628),np.float32((250,247,238)),(t2-w0)*2.2+(.04 if t2>=w0 else 0),b-t2,False,True)
        for w0,x,k,s,dx,ln,c in L:word(im,x,k,s,105+dx,Y+(ln if not one else .6)*128,np.float32((LCOL if lt else COL)[c])*fade,(t2-w0)*2.2+(.04 if t2>=w0 else 0),b-t2,False,lt)
if __name__=='__main__':
    E.D,I,O,a=sys.argv[1:5];os.makedirs(O,exist_ok=True);fr=list(range(DUR)) if a=='all' else [int(x) for x in a.split(',')]
    if len(sys.argv)>5:s,r=map(int,sys.argv[5].split('/'));fr=fr[r::s]
    for g in fr:
        t=g/24;x=active(t);ci=next((i for i,c in enumerate(CUTS) if c[1]-.02<=t<c[2]-.02),None);im=render(x,t) if x else cut2(ci,t) if ci is not None else full_bleed(cv2.cvtColor(cv2.imread(f'{I}/{remap(g):04d}.jpg'),cv2.COLOR_BGR2RGB))
        im=np.ascontiguousarray(move(np.float32(im),t))*max(0,min(1,(DUR/24-t)/.2));im=im if light(t) else im*SHADE;caption(im,t);cv2.imwrite(f'{O}/{g:04d}.jpg',cv2.cvtColor(np.clip(im,0,255).astype(np.uint8),cv2.COLOR_RGB2BGR),[1,95])
