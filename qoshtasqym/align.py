import torch,json,soundfile as sf,numpy as np
exec(open('sc.py').read().split("def score")[0])
LN=[((12.3,16.0),"қоштасқым келмейді"),((15.9,19.95),"сеніменен мәңгіге"),((19.95,23.9),"қалай жіберемін мен"),((23.7,27.8),"сүйемін сені әлі де")]
out=[]
for (a,b),s in LN:
    E=(em('v4n.wav',a,b)+em('a4n.wav',a,b)).numpy()/2;toks=[];own=[]
    for wi,w in enumerate(s.split()):
        for ci,c in enumerate(w):
            for q in R[c]:toks.append(V[q]);own.append((wi,ci))
    T,N=len(E),len(toks);S=2*N+1;lab=np.zeros(S,int);lab[1::2]=toks;f=np.full(S,-1e9);f[0]=E[0,0];f[1]=E[0,toks[0]];bp=np.zeros((T,S),int)
    same=np.r_[True,True,(lab[2:]==lab[:-2])]|(lab==0)
    for t in range(1,T):
        c2=np.r_[-1e9,-1e9,f[:-2]];c2[same]=-1e9;C=np.stack([f,np.r_[-1e9,f[:-1]],c2]);k=C.argmax(0);bp[t]=k;f=C.max(0)+E[t,lab]
    s_=S-1 if f[-1]>f[-2] else S-2;st={}
    for t in range(T-1,-1,-1):
        if s_%2:st[s_//2]=a+t*(b-a)/T
        s_-=bp[t,s_]
    W=[{'w':w,'c':[None]*len(w)} for w in s.split()]
    for i,(wi,ci) in enumerate(own):
        if W[wi]['c'][ci] is None:W[wi]['c'][ci]=round(float(st[i]),3)
    out.append({'words':W});print([(w['w'],w['c']) for w in W])
json.dump(out,open('/home/user/Montazh-1/qoshtasqym/lyrics_timing.json','w'),ensure_ascii=False,indent=0)
