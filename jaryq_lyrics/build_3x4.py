"""build_3x4.py song.mp4 clip.mp4 [out.mp4]
Static lyric block over the letterboxed film clip, reframed shot by shot to a full 3:4 picture."""
import os, subprocess, sys, tempfile
import numpy as np
here = os.path.dirname(os.path.abspath(__file__))
song, clip = map(os.path.abspath,sys.argv[1:3])
out = os.path.abspath(sys.argv[3]) if len(sys.argv)>3 else here+'/jaryq_3x4.mp4'
# The one cut too dark to hard-code by eye: picture gets taller when the restaurant scene starts.
raw = subprocess.run(['ffmpeg','-v','error','-i',clip,'-vf',r"select='between(n\,596\,680)',crop=720:4:0:138,scale=1:1",'-fps_mode','passthrough','-f','rawvideo','-pix_fmt','gray','-'],stdout=subprocess.PIPE,check=True).stdout
R = 596+int(np.flatnonzero(np.frombuffer(raw,np.uint8)>24)[0]); print('restaurant starts at frame',R)
N,F,B = (148,656,.85),(137,692,.55),(120,710,.55)   # top, height, brightness
# first frame, end frame, x at start, x at end, kind. Frames 331-497 are left out to fit the song.
SHOTS = [(0,59,113,113,N),(59,133,113,113,N),(133,185,0,205,N),(185,272,110,110,N),(272,331,130,130,N),
 (497,540,190,190,N),(540,596,130,130,N),(596,R,150,150,N),(R,681,130,130,F),(681,696,40,40,B),
 (696,755,110,110,B),(755,808,113,113,N),(808,859,90,90,B),(859,907,0,185,B),(907,952,185,185,B),
 (952,1000,185,185,B),(1000,1044,110,185,B),(1044,1090,70,70,B),(1090,1103,60,60,B),(1103,1146,150,150,B)]
n = len(SHOTS); fc = f'[0:v]split={n}'+''.join(f'[a{i}]' for i in range(n))+';'
for i,(a,b,x0,x1,(y,h,k)) in enumerate(SHOTS):
    w = h*3//4//2*2; p = f'(n/{b-a})'
    fc += (f"[a{i}]trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS,crop={w}:{h}:x='{x0}+{x1-x0}*{p}*{p}*(3-2*{p})':y={y},"
           f"scale=1080:1440:flags=lanczos,setsar=1,format=gbrp,colorchannelmixer=rr={k}:gg={k}:bb={k}[s{i}];")
fc += ''.join(f'[s{i}]' for i in range(n))+f'concat=n={n}[c];[c]unsharp=5:5:0.3,tpad=stop_mode=clone:stop_duration=1[bg];[bg][2:v]overlay=format=gbrp,fade=out:st=32.07:d=0.6,format=yuv420p[v]'
with tempfile.TemporaryDirectory() as t:
    subprocess.run([sys.executable,'block.py',t+'/t.png','1080','1440','25','29'],cwd=here,check=True)
    subprocess.run(['ffmpeg','-v','error','-y','-i',clip,'-i',song,'-i',t+'/t.png','-filter_complex',fc,'-map','[v]','-map','1:a',
      '-c:v','libx264','-preset','medium','-crf','18','-c:a','copy','-t','32.67','-movflags','+faststart',out],check=True)
