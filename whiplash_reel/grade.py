import cv2,numpy as np
def grade_float(x):
    # x: BGR 0..1 ; Whiplash amber, with lifted exposure
    lin=np.power(x,2.2)*2.95
    b,g,r=lin[...,0],lin[...,1],lin[...,2]
    Y=.25*r+.60*g+.15*b
    # pull the red-lamp cast toward gold: borrow green from red, kill blue/magenta
    r2=.80*r+.20*Y; g2=.86*g+.062*r+.04*Y; b2=.44*b+.06*g
    o=np.stack([b2,g2,r2],-1)
    o=o/(1+.50*o)*1.20                       # soft shoulder
    o=np.power(np.clip(o,0,None),1/2.2)
    o=np.clip(o,0,1); o=o*(1-.9)+.9*(o*o*(3-2*o))   # contrast S
    L=(o@np.array([.1,.6,.3]))[...,None]
    sh=np.array([.012,.022,.030]); o=o+sh*(1-L)**3     # warm-olive blacks
    o=o*(1-.10*L)+.10*L*np.array([.62,.86,.98])        # gold highlights
    return np.clip(o,0,1)
