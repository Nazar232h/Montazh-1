import numpy as np
from grade import grade_float
n=33;a=np.linspace(0,1,n)
B,G,R=np.meshgrid(a,a,a,indexing='ij')
o=grade_float(np.stack([B,G,R],-1)).reshape(-1,3)[:,::-1]
open("w.cube","w").write(f"LUT_3D_SIZE {n}\n"+"\n".join("%.5f %.5f %.5f"%tuple(x) for x in o))
