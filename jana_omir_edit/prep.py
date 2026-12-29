import librosa,numpy as np,json
from fontTools.ttLib import TTFont
for a in ('cyrillic','cyrillic-ext','latin'):
    for fam,w,k in (('fira-sans-extra-condensed',900,'s'),('unbounded',800,'u')):
        f=TTFont(f'node_modules/@fontsource/{fam}/files/{fam}-{a}-{w}-normal.woff2');f.flavor=None;f.save(f'out/{k}_{a}.ttf')
y,sr=librosa.load('a.wav',sr=22050)
S=np.abs(librosa.stft(y,n_fft=1024,hop_length=147)) # 150 fps
fr=librosa.fft_frequencies(sr=sr,n_fft=1024)
C=librosa.feature.chroma_stft(y=y,sr=sr,hop_length=147); L=np.log1p(S)
A=L[:,int(2.0*150):int(12.4*150)]
sc=[(float((A*L[:,int(2.0*150)+o:int(12.4*150)+o]).sum()/np.linalg.norm(A)/np.linalg.norm(L[:,int(2.0*150)+o:int(12.4*150)+o])),o/150) for o in range(1500,1780) if int(12.4*150)+o<L.shape[1]]
print('offset',sorted(sc)[-3:])
b=S[fr<130].sum(0); b=b/np.percentile(b,99.5)
d=np.maximum(0,np.diff(b,prepend=0)); pk=librosa.util.peak_pick(d,pre_max=12,post_max=12,pre_avg=30,post_avg=30,delta=.08,wait=22)
print('kicks',[(round(p/150,2),round(float(b[p:p+8].max()),2)) for p in pk])
json.dump([round(float(x),3) for x in np.minimum(b,1)],open('out/bass.json','w'))
json.dump([[p/150,float(min(1,b[p:p+8].max()))] for p in pk],open('out/kicks.json','w'))
