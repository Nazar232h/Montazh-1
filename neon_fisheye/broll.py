"""Fetch free-licence Mixkit cutaways + sound effects and extract the frames used. usage: broll.py WORKDIR"""
import sys,os,urllib.request,subprocess as sp,concurrent.futures as cf
WK=sys.argv[1]; H={"User-Agent":"Mozilla/5.0 (compatible; media-fetch/1.0)"}
# id: start second. All carry Mixkit's "Stock Video Free License".
V={5036:1,28893:1,4422:0,50951:2,1610:0,52304:1,2091:1,1706:1,2374:2.2,41180:.5,42048:5,3903:1,52299:1,4431:1,4449:1,28889:2,52312:1}
A=[1491,1714,1492,1300,1279,1438,1432,702,704,711,710,709,703,705,701,1059,2908,1143,2782,2596,790,2358,2354,1329,275,2595,2594,772,2589,2198]
def get(u,f):
    if not os.path.exists(f): open(f,'wb').write(urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=90).read())
def v(i):
    f=f'{WK}/br/v/{i}.mp4'; get(f'https://assets.mixkit.co/videos/{i}/{i}-720.mp4',f)
    sp.run(['ffmpeg','-v','error','-y','-ss',str(V[i]),'-t','2.2','-i',f,'-vf','fps=30,scale=1440:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1440:1080','-q:v','2',f'{WK}/bf/{i}_%03d.jpg'],check=True); return i
for d in ('br/v','br/s','bf'): os.makedirs(f'{WK}/{d}',exist_ok=True)
with cf.ThreadPoolExecutor(4) as ex: print(list(ex.map(v,V))); list(ex.map(lambda i:get(f'https://assets.mixkit.co/active_storage/sfx/{i}/{i}-preview.mp3',f'{WK}/br/s/{i}.mp3'),A))
