"""Downloads the CC0 / public-domain art and cuts out the backgrounds -> raw/, cut/.
Needs: pip install numpy opencv-python-headless onnxruntime"""
import cv2, numpy as np, onnxruntime as ort, os, urllib.request
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.abspath(__file__)))
# accession number -> bottom crop (removes museum stands)
CUT = {'1972.70':1,'1955.557':1,'1972.69':1,'1949.158':1,'1950.581':1,'1977.33':.69,'1923.97':1,'1985.190':1,
 '1942.1087':1,'1997.146':1,'1963.504':.81,'1984.220':1,'1989.74':1,'1938.426':1,'1927.209':1,'1926.53':1,'1968.101':1,
 '1929.980':1,'1952.513':.88,'1914.663':1,'1961.417':1,'1916.2011':1,'1921.1018.b':1,'1916.655':1,'1960.56':.74,
 '1930.739':1,'1965.24.b':1,'2004.30.b':1,'1972.158.1':1,'1972.158.2':1,'1973.85.a':1,'1981.1.a':1,'1919.913':1,
 '1975.101':1,'1977.206':1,'1962.39':.88,'1930.205':.97,'1930.206':1,'1930.218':1,'1985.333':1,'1977.68':1,'1989.267':1,'1952.90':1}
PRINTS = ['1930.219','1985.361','1974.78','1985.332','1930.189','1959.136.1','1985.134.1']
WAVE = 'https://upload.wikimedia.org/wikipedia/commons/a/a5/Tsunami_by_hokusai_19th_century.jpg'
MODEL = 'https://github.com/danielgatis/rembg/releases/download/v0.0.0/isnet-general-use.onnx'
def get(u, p):
    if os.path.exists(p): return
    r = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent':'montage-bot/1.0'}))
    open(p,'wb').write(r.read())
if __name__ == '__main__':
    for d in ('raw','cut','models'): os.makedirs(d, exist_ok=True)
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(lambda n: get(f'https://openaccess-cdn.clevelandart.org/{n}/{n}_print.jpg', f'raw/{n}.jpg'), list(CUT)+PRINTS))
    get(WAVE,'raw/wave.jpg'); get(MODEL,'models/isnet-general-use.onnx')
    s = ort.InferenceSession('models/isnet-general-use.onnx')
    for n, bot in CUT.items():
        im = cv2.imread(f'raw/{n}.jpg'); k = min(1, 2200/max(im.shape[:2])); im = cv2.resize(im,None,fx=k,fy=k,interpolation=3)
        x = cv2.resize(im,(1024,1024),interpolation=3)[:,:,::-1].astype(np.float32)/255-.5
        m = s.run(None,{s.get_inputs()[0].name:x.transpose(2,0,1)[None]})[0][0,0]
        m = (m-m.min())/(m.max()-m.min()); m = np.clip((cv2.resize(m,im.shape[1::-1],interpolation=2)-.35)/.3,0,1)
        c,l,st,_ = cv2.connectedComponentsWithStats((m>.5).astype(np.uint8))
        m *= cv2.dilate((l==1+st[1:,4].argmax()).astype(np.uint8),np.ones((5,5)))
        if n in ('1972.70','1955.557','1950.581','1977.33','1972.69'):   # masks: fill eye / mouth holes with black
            f = np.zeros((m.shape[0]+2,m.shape[1]+2),np.uint8); b=(m>.5).astype(np.uint8); cv2.floodFill(b,f,(0,0),2)
            h = cv2.GaussianBlur((b==0).astype(np.float32),(0,0),2)[...,None] if False else (b==0)[...,None]
            m = np.maximum(m,h[...,0]); im = np.where(h,(im*.15).astype(np.uint8),im)
        ys,xs = np.where(m>.5); a = np.dstack([im,(m*255).astype(np.uint8)])[ys.min():ys.max()+1,xs.min():xs.max()+1]
        cv2.imwrite(f'cut/{n}.png', a[:int(a.shape[0]*bot)])
