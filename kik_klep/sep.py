import torch,soundfile as sf,numpy as np
from demucs.pretrained import get_model
from demucs.apply import apply_model
torch.set_num_threads(3)
x,sr=sf.read("work/song.wav",dtype="float32");x=torch.tensor(x.T)[None]
m=get_model("htdemucs");ref=x.mean();s=x.std()
y=apply_model(m,(x-ref)/s,shifts=0)[0]*s+ref
d=dict(zip(m.sources,y.numpy()))
sf.write("work/inst.wav",(d["drums"]+d["bass"]+d["other"]).T,sr);sf.write("work/voc.wav",d["vocals"].T,sr)
