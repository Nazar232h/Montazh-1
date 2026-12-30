import numpy as np,onnxruntime as ort
from PIL import Image,ImageFilter
s1=ort.InferenceSession('u2h.onnx');s2=ort.InferenceSession('isnet.onnx')
def run(s,im,n,me,sd):
    a=np.asarray(im.resize((n,n),Image.LANCZOS)).astype(np.float32)/255;a=(a-me)/sd
    m=s.run(None,{s.get_inputs()[0].name:a.transpose(2,0,1)[None].astype(np.float32)})[0][0,0]
    m=(m-m.min())/(m.max()-m.min()+1e-6)
    return np.asarray(Image.fromarray((m*255).astype('uint8')).resize(im.size,Image.BICUBIC)).astype(np.float32)/255
for a,b,l,r in [(485,552,180,190),(583,646,185,200),(885,1000,235,190)]:
    for f in range(a,b,2):
        c=Image.open(f'src/cof/{f:04d}.jpg').convert('RGB').crop((0,350,720,1070))
        h=run(s1,c,320,[.485,.456,.406],[.229,.224,.225]);i=run(s2,c,1024,[.5]*3,[1]*3)
        head=h[80:200].sum(0);cx=(head*np.arange(720)).sum()/max(head.sum(),1)
        x=np.arange(720);w=np.clip((x-(cx-l))/12,0,1)*np.clip(((cx+r)-x)/12,0,1)
        m=np.maximum(h,i*w);m=np.clip((m-.35)/.45,0,1)
        c.putalpha(Image.fromarray((m*255).astype('uint8')).filter(ImageFilter.GaussianBlur(.8)))
        c.save(f'src/cut/cof{f:04d}.png',compress_level=1)
for d,a,b in [('ski',1,70),('ski',517,600),('cof',1395,1474)]:
    for f in range(a,b):
        im=Image.open(f'src/{d}/{f:04d}.jpg').convert('RGB');im.putalpha(Image.open(f'src/mask/{d}{f:04d}.png').convert('L'));im.save(f'src/cut/{d}{f:04d}.png',compress_level=1)
print('done')
