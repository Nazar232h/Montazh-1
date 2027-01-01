"""Орнамент для тюбетеек и каймы — нарисован кодом (бараний рог, қошқар мүйіз)."""
import numpy as np
from PIL import Image,ImageDraw
def horn(d,x,y,s,col,w,up=1):
    for g in(-1,1):
        p=[(x,y)]
        for t in np.linspace(0,1,40):
            a=-np.pi/2+t*3.6*np.pi/2*1.15;r=s*.34*(1-.62*t);p.append((x+g*(s*.40+r*np.cos(a+np.pi)*1.0),y-up*(s*.55+r*np.sin(a+np.pi)*-1)))
        d.line(p,fill=col,width=w,joint='curve')
    d.line([(x,y+up*s*.35),(x,y-up*s*.15)],fill=col,width=w);d.ellipse([x-w,y+up*s*.35-w,x+w,y+up*s*.35+w],fill=col)
def make(path):
    W,H=2400,800;A=(232,226,212);B=(22,20,22)
    im=Image.new('RGB',(W,H),A);d=ImageDraw.Draw(im);Y=lambda u:int(H*(1-u))
    d.rectangle([0,Y(.05),W,H],fill=B);d.rectangle([0,Y(.44),W,Y(.395)],fill=B)
    for i in range(16):horn(d,(i+.5)*W/16,Y(.215),118,B,11,1 if i%2 else -1)
    for i in range(4):
        x=i*W/4;d.rectangle([x-26,0,x+26,Y(.42)],fill=B);d.rectangle([W-26,0,W,Y(.42)],fill=B)
        c=x+W/8;horn(d,c,Y(.60),150,B,13,1);horn(d,c,Y(.72),150,B,13,-1)
    d.rectangle([0,0,W,Y(.965)],fill=B);im.save(path+'/hat.png')
    im=Image.new('RGB',(256,1024),B);d=ImageDraw.Draw(im)
    for i in range(4):horn(d,128,128+256*i,150,A,15,1 if i%2 else -1)
    d.rectangle([0,0,16,1024],fill=A);d.rectangle([240,0,256,1024],fill=A);im.save(path+'/trim.png')
if __name__=='__main__':import sys;make(sys.argv[1])
