# stills.sh папка t1 t2 ... — контрольные кадры в 3 процесса + общий лист sheet.png
o="$1"; shift; mkdir -p "$o"; n=$(( ($#+2)/3 ))
printf '%s\n' "$@" | xargs -P 3 -n "$n" python3 reel.py still "$o" 2>&1 | tail -8
cd "$o" && python3 -c "
import cv2,glob,numpy as np
f=sorted(glob.glob('f_*.jpg'));t=[cv2.putText(cv2.resize(cv2.imread(x),(480,360),interpolation=cv2.INTER_AREA),x[2:8],(5,20),0,.6,(0,255,0),2) for x in f]
while len(t)%4:t.append(t[0]*0)
cv2.imwrite('sheet.png',np.vstack([np.hstack(t[i:i+4]) for i in range(0,len(t),4)]))"
