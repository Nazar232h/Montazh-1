from shots import FPS
# shot, ref in, ref out, punch-in zoom
CUT=[(0,2.35,4.15,1),(1,7.25,8.45,1),(1,11.4,13.65,1),(4,23.85,26.55,1),(8,40.2,42.5,1),(9,42.85,44.35,1),(10,44.95,47.05,1),(11,48.2,50.1,1),(11,51.25,52.9,1.13)]
def frames(j): i,a,b,z=CUT[j]; return i,round(a*FPS),round(b*FPS),z
