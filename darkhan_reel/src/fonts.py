import glob
from fontTools.ttLib import TTFont
from fontTools.merge import Merger
for p,w in [("inter-tight","300"),("inter-tight","700"),("inter-tight","800"),("pangolin","400"),("marck-script","400")]:
    fs=[]
    for s in ["cyrillic","latin"]:
        f=TTFont(f"f/{p}/package/files/{p}-{s}-{w}-normal.woff2"); f.flavor=None
        for t in ["GSUB","GPOS","GDEF"]:
            if t in f and t!="GPOS": del f[t]
        o=f"f/{p}-{s}-{w}.ttf"; f.save(o); fs.append(o)
    try: m=Merger().merge(fs)
    except Exception as e:
        print("retry",p,w,e)
        for o in fs:
            f=TTFont(o); 
            if "GPOS" in f: del f["GPOS"]
            f.save(o)
        m=Merger().merge(fs)
    m.save(f"f/{p}-{w}.ttf"); print(p,w,len(m.getBestCmap()))
