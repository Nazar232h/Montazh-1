import torch,soundfile as sf,numpy as np
from demucs.pretrained import get_model; from demucs.apply import apply_model
torch.set_num_threads(4); m=get_model('htdemucs'); x,r=sf.read('ref.wav',dtype='float32'); x=torch.tensor(x.T); mu,sd=x.mean(),x.std()
o=apply_model(m,((x-mu)/sd)[None],overlap=.25,shifts=0)[0]*sd+mu; v=o[m.sources.index('vocals')]
sf.write('voc.wav',v.T.numpy(),r,subtype='FLOAT'); sf.write('mus.wav',(x-v).T.numpy(),r,subtype='FLOAT')
V=v.mean(0).numpy(); M=(x-v).mean(0).numpy(); db=lambda a:20*np.log10(np.sqrt((a**2).mean())+1e-6)
for t in range(0,57): print(t,'v%.0f m%.0f'%(db(V[t*r:(t+1)*r]),db(M[t*r:(t+1)*r])),end=' | ')
h=r//20; print('\nvoice fine:'); 
for a,b in((1.5,4.8),(6.6,9.4),(11,14),(23.5,26.8),(39.8,53)): print(a,' '.join('%.0f'%db(V[int(t*r):int(t*r)+h]) for t in np.arange(a,b,.1)))
