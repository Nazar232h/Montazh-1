import os,sys,torch,time
os.environ['HF_HUB_DISABLE_TELEMETRY']='1'
from diffusers import AutoPipelineForText2Image
G=sys.argv[1]
torch.set_num_threads(4)
p=AutoPipelineForText2Image.from_pretrained('stabilityai/sd-turbo',torch_dtype=torch.float32,variant='fp16',cache_dir=G+'/../models/hf');p.set_progress_bar_config(disable=True);print('loaded',flush=True)
A='35mm film photo, '
P=dict(
sea=A+'adult woman with long dark hair in a long coat seen from behind, standing on a beach looking at the sea, wide shot, overcast, grain',
street=A+'adult woman with long black hair in oversized jacket walking away down a night city street, seen from behind, neon lights, wide shot',
window=A+'dark silhouette of an adult woman with long hair standing by a bright window with curtains, backlit, back view',
sunset=A+'black silhouette of an adult woman with long hair against orange sunset sky, back view, waist up',
hair=A+'close up of back of head of an adult woman with long dark hair blowing in the wind, field background, seen from behind',
snow=A+'adult woman in red coat and long dark hair seen from behind, walking in the snow, winter park, black trees',
umbrella=A+'adult woman under a black umbrella in the rain seen from behind, long coat, city street, black and white',
metro=A+'adult woman with long dark hair in a sweater seen from behind, standing on a subway platform, train passing motion blur',
white1='studio photo, adult woman with long dark hair wearing white shirt and jeans, full body seen from behind, plain grey background',
white2='studio photo, adult woman with long dark hair wearing long coat, back turned to camera, full body, plain white background',
white3='studio photo, back view of an adult woman with long dark hair wearing white sweater, waist up, plain grey background',
white4='studio photo, adult woman with long black hair wearing a long white dress, walking away, back view, full body, plain grey background')
from PIL import Image
for sd in map(int,sys.argv[2].split(',')):
    for k,q in P.items():
        f=f'{G}/{k}_{sd}.png'
        if os.path.exists(f):continue
        t=time.time();p(q,num_inference_steps=3,guidance_scale=0.0,height=512,width=512,generator=torch.Generator().manual_seed(sd)).images[0].save(f);print(k,sd,round(time.time()-t,1),flush=True)
