"""python3 merge.py <подкадры> <кадры>: усредняет подкадры в линейном свете + лёгкое плёночное зерно."""
import sys,glob,os,numpy as np
from collections import defaultdict
from multiprocessing import Pool
from PIL import Image
src,dst=sys.argv[1:3];G=defaultdict(list)
for f in sorted(glob.glob(src+'/*.jpg')):G[os.path.basename(f)[:4]].append(f)
LUT=(np.arange(256)/255.)**2.2
def go(it):
    k,fs=it;x=sum(LUT[np.asarray(Image.open(f).convert('RGB'))] for f in fs)/len(fs);x=x**(1/2.2)*255
    g=np.random.default_rng(int(k)).normal(0,2.6,x.shape[:2])[...,None];Image.fromarray((x+g).clip(0,255).astype('u1')).save(f'{dst}/{k}.jpg',quality=95)
if __name__=='__main__':
    os.makedirs(dst,exist_ok=True)
    with Pool(4) as p:p.map(go,sorted(G.items()),4)
    print(len(G))
