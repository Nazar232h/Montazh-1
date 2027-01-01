"""python3 captions.py <чистые кадры> <выход> <all | n,n> [доли/номер] — титры по словам песни поверх чистого слоя (full.py с NOTEXT=1).
Правка текста — в CHORUS и VERSE: (секунда появления, слово, шрифт, кегль, сдвиг x, строка 0/1, цвет)."""
import sys,os;sys.dont_write_bytecode=True
from full import *
U=3.5545                                   # длина одного круга припева, с
CHORUS=[.62+U*k for k in range(4)]+[44.10+U*k for k in range(4)]+[79.62+U*k for k in range(4)]
G=[]                                       # (начало, конец, [(t,слово,шрифт,кегль,dx,строка,цвет)])
for k,s in enumerate(CHORUS):
    n=s+U
    if k in(3,7):n=s+3.3
    G.append((s,s+1.76,[(s,'BIZ JARA ALAMYZ','mi',118,0,0,'w'),(s+.90,'AITSHY MAGAN','ma',112,150,1,'y' if k%2 else 'p')]))
    G.append((s+1.76,n,[(s+1.76,'Why not?','gv',330,30,.75,'r' if k%2==0 else 'w')]))
G.append((93.84,99,[(93.84,'Why not?','gv',330,30,.75,'w')]))
VERSE=[(15.5,18.35,[(15.5,'Барады','gv',240,0,0,'w'),(17.55,'[тағы]','mi',110,620,1,'r')]),
 (18.45,21.95,[(18.45,'Жүрегім','bs',190,0,0,'w'),(20.7,'[түнді]','mi',120,520,1,'r')]),
 (24.25,26.85,[(24.25,'[жасты]','mi',140,0,1,'w')]),(26.9,28.75,[(26.9,'көзден','bs',180,0,0,'y'),(27.4,'[еш кетпес]','mi',115,330,1,'w')]),
 (31.2,32.95,[(31.2,'көңілім','bs',185,0,0,'w'),(32.25,'[түскен]','mi',115,430,1,'r')]),(33.0,34.85,[(33.0,'Еріксіз','gv',250,0,.6,'w')]),
 (34.9,36.5,[(34.9,'мен ағаммен','ma',92,0,0,'w'),(36.0,'[шай]','mi',140,330,1,'r')]),(36.6,38.25,[(36.6,'Ер жетіп','gv',250,0,0,'w'),(37.65,'[қалыппыз]','mi',115,420,1,'r')]),
 (38.3,40.0,[(38.3,'кешегі','bs',190,0,.6,'y')]),(40.1,42.3,[(40.1,'Үміттің','bs',190,0,.5,'w')]),(42.35,44.05,[(42.35,'[біз өз]','mi',150,0,.6,'r')]),
 (59.75,62.0,[(59.75,'кассет','bs',165,0,0,'w'),(60.6,'[контент]','mi',115,400,1,'r')]),
 (63.35,65.6,[(63.35,'[пакет]','mi',150,0,.6,'y')]),
 (69.2,70.1,[(69.2,'әрі','bs',180,0,0,'w'),(69.5,'[қарай]','mi',130,260,1,'y')]),(70.15,72.4,[(70.15,'әрі','bs',180,0,0,'w'),(70.8,'[қарай]','mi',130,260,1,'r')]),
 (72.5,75.5,[(72.5,'қарап','bs',185,0,0,'w'),(73.2,'[бәрін]','mi',130,420,1,'r')]),(75.65,77.9,[(75.65,'үйге','bs',200,0,.6,'y')]),
 (78.0,79.55,[(78.0,'бәрін','bs',190,0,.6,'w')])]
G+=VERSE
COL=dict(w=CR,r=RO,p=PK,y=PY);LCOL=dict(w=DB,r=DR,p=DR,y=DR)
def place(t):
    """где стоят титры: на карточках и общих планах — сверху, иначе снизу, чтобы не закрывать лица"""
    c=next((c for c in CUTS if c[1]-.02<=t<c[2]-.02),None)
    if c:return (70,165,118,True) if c[0]=='card' else (110,870,125,False)
    return (110,175,120,False) if seg(t)[3]=='ring' else (110,870,125,False)
def caption(im,t):
    X,Y,LH,light=place(t);fade=max(0,min(1,(DUR/24-t)/.2))
    for a,b,L in G:
        if not a<=t<b:continue
        for w0,x,k,s,dx,ln,c in L:
            if light and k=='gv':s=int(s*.8)
            y=Y+LH*ln+(18 if Y<300 and k=='gv' else 0)
            word(im,x,k,s,X+dx,y,np.float32((LCOL if light else COL)[c])*fade,t-w0,b-t,False,light)
if __name__=='__main__':
    I,O,a=sys.argv[1:4];os.makedirs(O,exist_ok=True);fr=list(range(DUR)) if a=='all' else [int(x) for x in a.split(',')]
    if len(sys.argv)>4:s,r=map(int,sys.argv[4].split('/'));fr=fr[r::s]
    for g in fr:
        im=cv2.cvtColor(cv2.imread(f'{I}/{g:04d}.jpg'),cv2.COLOR_BGR2RGB).astype(np.float32);caption(im,g/24);cv2.imwrite(f'{O}/{g:04d}.jpg',cv2.cvtColor(np.clip(im,0,255).astype(np.uint8),cv2.COLOR_RGB2BGR),[1,95])
