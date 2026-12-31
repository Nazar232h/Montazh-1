import sys,os;from pro import *
from multiprocessing import Pool
def w(i): Z[i]=render(i);return i
if len(sys.argv)<2 or not os.path.exists('clips/z.npy'): Z=np.lib.format.open_memmap('clips/z.npy','w+',np.uint8,(N,CH,CW,4))
else: Z=np.load('clips/z.npy',mmap_mode='r+')
if __name__=='__main__':
    I=range(N) if len(sys.argv)<2 else [i for a in sys.argv[1:] for i in range(int(float(a.split('-')[0])*24),min(N,int(float(a.split('-')[1])*24)+1))]
    with Pool(4) as p:
        for _ in p.imap_unordered(w,I,3):pass
