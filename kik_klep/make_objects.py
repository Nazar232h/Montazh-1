import cv2,numpy as np,glob,os
from rembg import remove,new_session
from PIL import Image
def save(n,a,M=1100):
    ys,xs=np.nonzero(a[...,3]>12); a=a[ys.min():ys.max()+1,xs.min():xs.max()+1]; k=min(1,M/max(a.shape[:2])); Image.fromarray(a).resize((int(a.shape[1]*k),int(a.shape[0]*k)),Image.LANCZOS).save(f"obj/{n}.png")
for n,k in dict(megaphone="Megaphone_01",boombox="boombox",bust="marble_bust_01",saber="wooden_handle_saber",watch="vintage_pocket_watch",books="book_encyclopedia_set_01",dart="dartboard",lighter="vintage_lighter",camera="vintage_video_camera",chest="treasure_chest",clock="alarm_clock_01",tv="television_02",cassette="cassette_player",lamp="vintage_oil_lamp",whorse="horse_statue_01").items(): save(n,np.asarray(Image.open(f"img/ph/{k}.png").convert("RGBA")))
s=new_session("isnet-general-use")
for n,k in dict(horse="132819",eagle="154223",gauntlet="96359").items():
    f=f"img/cma/{k}.jpg"
    if not os.path.exists(f): print("missing",k,[os.path.basename(x) for x in glob.glob("img/cma/*")]); continue
    save(n,np.asarray(remove(Image.open(f).convert("RGB"),session=s)))
r=np.asarray(Image.open(glob.glob("img/nasa/*0006.jpg")[0]).convert("RGB")).astype(float); l=r.max(2); a=np.clip((l-14)/70,0,1)
yy,xx=np.mgrid[:r.shape[0],:r.shape[1]]; e=np.minimum.reduce([xx,yy+80,r.shape[1]-xx,r.shape[0]-yy])/110; a*=np.clip(e,0,1)
save("rocket",np.dstack([np.clip(r*1.25,0,255),a*255]).astype(np.uint8),1280)
