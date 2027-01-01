# обработка голоса: чистый слой -> тон -> де-эссер -> компрессия -> лёгкое тепло и воздух
import sys,numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfiltfilt,sosfilt
from pedalboard import *
def go(i,o):
    sr,x=wavfile.read(i); x=x.astype(np.float32)/32768
    def peak(T,x): return Pedalboard(T)(x,sr)
    x=peak([HighpassFilter(80),PeakFilter(210,-3,.9),PeakFilter(380,-3.5,1.0),PeakFilter(1500,2.5,.8),PeakFilter(3200,6.5,.7),HighShelfFilter(6500,5,.7)],x)
    x=x/np.abs(x).max()*.7
    # де-эссер: прижимаем 5-9 кГц только когда они выскакивают
    b=sosfiltfilt(butter(2,[4800,9500],"band",fs=sr,output="sos"),x); e=np.sqrt(sosfiltfilt(butter(1,35,fs=sr,output="sos"),b**2).clip(1e-10)); th=np.percentile(e,93)
    x=x-b*(1-np.minimum(1,(th/e)**.7))
    x=peak([Compressor(-22,2.6,6,120),Compressor(-14,2,1.5,60)],x.astype(np.float32)); x=x/np.abs(x).max()*.8
    # гармоники от середины возвращают "воздух", которого нет в записи
    m=sosfiltfilt(butter(2,[1800,5000],"band",fs=sr,output="sos"),x); h=np.tanh(m*9)/9; h=sosfiltfilt(butter(2,[5200,13000],"band",fs=sr,output="sos"),h-m*.0); x=x+h*.9
    x=x.astype(np.float32); room=Pedalboard([HighpassFilter(300),Reverb(room_size=.12,damping=.7,wet_level=1,dry_level=0,width=0)])(x,sr); x=x+room*.035
    x=Pedalboard([Limiter(-1.5,60)])(x.astype(np.float32),sr); x=x/np.abs(x).max()*.9
    wavfile.write(o,sr,x.astype(np.float32))
go(*sys.argv[1:3])
