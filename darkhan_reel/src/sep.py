import torch,soundfile as sf,sys
from demucs.pretrained import get_model
from demucs.apply import apply_model
torch.set_num_threads(4); m=get_model(sys.argv[1]); x,sr=sf.read("v44.wav",dtype="float32"); x=torch.tensor(x.T); mu,sd=x.mean(),x.std()
y=apply_model(m,((x-mu)/sd)[None],shifts=int(sys.argv[2]),overlap=.5,split=True)[0]*sd+mu
v=y[m.sources.index("vocals")]; sf.write(f"df/dm.wav",v.T.numpy(),sr); sf.write("df/music.wav",(x-v).T.numpy(),sr)
