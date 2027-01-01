import numpy as np,subprocess
from scipy.signal import butter,sosfilt
from scipy.io import wavfile
SR=48000; OFF=.6; D=26.5; n=int(SR*D); t=np.arange(n)/SR; r=np.random.RandomState(1)
v=wavfile.read("df/dmbl_m.wav")[1].astype(np.float32); V=np.zeros(n); a=int(OFF*SR); V[a:a+len(v)]=v[:n-a]; V*=.9/np.abs(V).max()
bp=lambda x,lo,hi:sosfilt(butter(2,[lo,hi],"band",fs=SR,output="sos"),x)
fx=np.zeros(n)
def add(T,x,g): i=int((T+OFF)*SR); x=x[:n-i]; fx[i:i+len(x)]+=x*g
def env(d,a,k): u=np.arange(int(d*SR))/SR; return np.minimum(u/a,1)*np.exp(-u*k)
def noise(d,lo,hi): x=bp(r.randn(int(d*SR)),lo,hi); return x/np.abs(x).max()
def scratch(T0,T1,g=.028):
    d=T1-T0; u=np.arange(int(d*SR))/SR; x=noise(d,1800,6500); m=np.abs(np.sin(2*np.pi*3.7*u+1.3*np.sin(u*5)))**1.6; add(T0,x*m*np.minimum(1,np.minimum(u,d-u)/.06),g)
def tear(T): d=.42; u=np.arange(int(d*SR))/SR; x=noise(d,700,8000)*(.35+.65*(np.interp(u,np.linspace(0,d,45),r.rand(45))>.45))*np.sin(np.pi*u/d)**.6; add(T,x,.2)
def tick(T,f=1900,g=.05): e=env(.05,.001,110); add(T,np.sin(2*np.pi*f*np.arange(len(e))/SR)*e,g)
for a,b in [(6.9,7.9),(8.3,10.4),(10.6,13),(18.3,21),(21.1,24.1)]: scratch(a,b)
for T in (6.55,13.0,18.02): tear(T)
for T,f in [(2.2,1400),(3.42,1900),(8.6,1500),(9.1,1700),(9.95,900),(21.1,900),(21.4,1500),(21.7,1600),(22,1700),(22.3,1800),(22.6,2000)]: tick(T,f)
add(7.2,noise(.45,300,2600)*env(.45,.05,9),.3)                               # задули свечи
u=np.arange(int(1.1*SR))/SR; add(12.4,noise(1.1,500,5000)*(u/1.1)**3,.12)      # нарастание
e=env(1.0,.002,4.5); u=np.arange(len(e))/SR; add(13.48,np.sin(2*np.pi*(38*u+70*(1-np.exp(-u*9))/9))*e,.5); add(13.48,noise(.9,90,1500)*env(.9,.002,7),.3)
# фон: тёмный аккорд -> тишина на "всё" -> светлый после "передумал"
def pad(fs,T0,T1,fi,fo,g):
    x=sum(np.sin(2*np.pi*f*q*t+i)*(1+.3*np.sin(t*(.5+.17*i)))/(1+.6*i) for i,f in enumerate(fs) for q in (1,1.003)); T=t-OFF; return x*np.clip((T-T0)/fi,0,1)*np.clip((T1-T)/fo,0,1)*g
B=pad([55,110,164.81,261.63,329.63],-.6,14.6,2.5,.25,.011)+pad([65.41,130.81,196,329.63,493.88],17.3,25.8,1.6,1.3,.012)
B=sosfilt(butter(2,1400,"low",fs=SR,output="sos"),B)
# ---- хук 2.4 с
HN=int(2.4*SR); hk=np.zeros(HN)
def ah(T,x,g): i=int(T*SR); x=x[:HN-i]; hk[i:i+len(x)]+=x*g
def boom(T,g,f=40): e=env(.9,.002,6); u=np.arange(len(e))/SR; ah(T,np.sin(2*np.pi*(f*u+80*(1-np.exp(-u*12))/12))*e,g); ah(T,noise(.3,120,2500)*env(.3,.001,16),g*.4)
q=v[int(7.12*SR):int(8.22*SR)].copy(); f=int(.03*SR); q[:f]*=np.linspace(0,1,f); q[-f:]*=np.linspace(1,0,f); ah(.50,q*.9/np.abs(v).max(),1)
boom(0,.4); boom(.48,.55,36)
for T in (1.12,1.28): u=np.arange(int(.22*SR))/SR; ah(T,noise(.22,1500,7000)*np.sin(np.pi*u/.22),.16)
u=np.arange(int(.9*SR))/SR; ah(1.32,noise(.9,400,6000)*(u/.9)**2.2,.16)
for T in (1.60,1.76,1.92,2.08): boom(T,.3,55)
d=int(.05*SR); z=int(2.24*SR); hk[z-d//4:z]*=np.linspace(1,0,d//4); hk[z:]=0
m=np.r_[hk,V+fx+B]; wavfile.write("mix.wav",SR,(np.tanh(np.stack([m,m],1)*.9)).astype(np.float32))
