import bpy,os
def mat(n,c,r=.6,metal=0,img=None,spec=.4,noise=0,sss=0,sheen=0):
    m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;b=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=metal;b.inputs['Specular IOR Level'].default_value=spec;b.inputs['Sheen Weight'].default_value=sheen
    if sss:b.inputs['Subsurface Weight'].default_value=sss;b.inputs['Subsurface Radius'].default_value=(.01,.004,.002);b.inputs['Subsurface Scale'].default_value=1
    if img:i=t.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(img);t.links.new(i.outputs[0],b.inputs['Base Color'])
    if noise:
        x=t.nodes.new('ShaderNodeTexNoise');x.inputs['Scale'].default_value=noise;x.inputs['Detail'].default_value=6;u=t.nodes.new('ShaderNodeBump');u.inputs['Strength'].default_value=.35;u.inputs['Distance'].default_value=.004;t.links.new(x.outputs[0],u.inputs['Height']);t.links.new(u.outputs[0],b.inputs['Normal'])
        if n!='floor':g=t.nodes.new('ShaderNodeTexCoord');t.links.new(g.outputs['Generated'],x.inputs['Vector'])
    return m
def build(tmp):
    return dict(skin=mat('skin',(.56,.33,.22),.48,noise=0,sss=.12),lip=mat('lip',(.36,.12,.10),.35),eye=mat('eye',(.8,.78,.74),.15),iris=mat('iris',(.015,.01,.008),.05,spec=.8),teeth=mat('teeth',(.8,.77,.7),.25),
     cloth=mat('cloth',(.022,.022,.026),.75,noise=7,sheen=.08),cloth2=mat('cloth2',(.012,.012,.014),.8),hair=mat('hair',(.014,.01,.008),.42,noise=60),hair2=mat('hair2',(.16,.05,.02),.42,noise=60),hat=mat('hat',(1,1,1),.8,img=tmp+'/hat.png'),trim=mat('trim',(1,1,1),.7,img=tmp+'/trim.png'),
     dark=mat('dark',(.01,.01,.01),.5),lens=mat('lens',(.003,.003,.004),.04,spec=.9),frame=mat('frame',(.5,.5,.5),.2,1),metal=mat('metal',(.55,.55,.56),.28,1),brass=mat('brass',(.9,.62,.25),.16,1),wood=mat('wood',(.34,.13,.045),.3,noise=5),wood2=mat('wood2',(.62,.38,.17),.35,noise=5),
     white=mat('white',(.8,.8,.78),.5),skinhead=mat('drumskin',(.75,.73,.68),.6),floor=mat('floor',(.5,.49,.47),.85,noise=2),drum=mat('drum',(.3,.02,.03),.25))
