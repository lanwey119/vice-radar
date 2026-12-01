import os, json, subprocess as sp
from pathlib import Path
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageOps
from kokoro import KPipeline
import torch
from diffusers import StableDiffusionPipeline

# Local inference, no paid API. SD 1.5 uses CreativeML Open RAIL-M.
model="stable-diffusion-v1-5/stable-diffusion-v1-5"
device="cuda" if torch.cuda.is_available() else "cpu"
pipe=StableDiffusionPipeline.from_pretrained(model,torch_dtype=torch.float16 if device=="cuda" else torch.float32).to(device)
pipe.enable_attention_slicing()
if device=="cpu": torch.set_num_threads(4)
voice=KPipeline(lang_code="e",repo_id="hexgrad/Kokoro-82M")
out=Path(os.environ.get("RENDER_OUTPUT_PATH","output-v5")); out.mkdir(exist_ok=True)
def ff(*args): sp.run(["ffmpeg","-y","-v","error",*map(str,args)],check=True)
def font(n): return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",n)
def wrap(d,t,f,w):
    lines=[]; line=""
    for word in t.split():
        trial=(line+" "+word).strip()
        if line and d.textlength(trial,font=f)>w: lines.append(line); line=word
        else: line=trial
    return "\n".join(lines+[line])
queue=json.loads(Path(os.environ.get("EDITORIAL_QUEUE_PATH","scripts/editorial_queue_v5.json")).read_text())
if os.environ.get("REQUIRE_GROWTH_DECISION")=="true" and any(not ep.get("growth_decision") for ep in queue):
    raise ValueError("Growth decision required for each episode")
for ep in queue:
    brand=ep.get("brand","VICE RADAR")
    if brand not in ("VICE RADAR","AUTO MIND") or ep.get("format","short")!="short":
        raise ValueError("Renderer supports only short-form VICE RADAR and AUTO MIND")
    horror=brand=="AUTO MIND"
    accent="#e6ab76" if horror else "#ff72bf"
    theme=", cinematic psychological mystery fiction, moody warm light and deep shadows, recognizable objects, vertical composition, no text, no logos" if horror else ", realistic cinematic editorial illustration, restrained magenta and cyan accent lighting, recognizable objects, vertical composition, no text, no logos"
    folder=out/ep["id"]; folder.mkdir(exist_ok=True)
    shots=[]; manifest=[]
    voice_id=os.environ.get("HORROR_VOICE" if horror else "NEWS_VOICE","em_alex")
    speed=float(os.environ.get("HORROR_VOICE_SPEED" if horror else "NEWS_VOICE_SPEED","0.94" if horror else "1.03"))
    if not 0.8 <= speed <= 1.2: raise ValueError("Voice speed outside supported range")
    for i,scene in enumerate(ep["scenes"]):
        spoken=scene["spoken"]; prompt=scene["visual"]
        for attempt in range(3):
            seed=int.from_bytes(__import__("hashlib").sha256(ep["id"].encode()).digest()[:4],"big")+i+attempt*1009
            safe_prompt=prompt if attempt==0 else "Family friendly technology editorial still life, objects only, no people, "+prompt
            result=pipe(safe_prompt+theme,negative_prompt="text, watermark, logo, blurry, screenshot, gameplay interface, nudity, sexual content, violence, people",width=384,height=640,num_inference_steps=20,guidance_scale=7.5,generator=torch.Generator(device=device).manual_seed(seed))
            if result.nsfw_content_detected is not None and not any(result.nsfw_content_detected):
                break
            print(f"Scene {i}: rejected image discarded, attempt {attempt+1}",flush=True)
        else:
            raise RuntimeError("No approved image after three attempts; stop for review")
        raw=folder/f"scene-{i:02}.png"; result.images[0].save(raw)
        im=ImageOps.fit(result.images[0].convert("RGB"),(1080,1920),method=Image.Resampling.LANCZOS)
        overlay=Image.new("RGBA",im.size); d=ImageDraw.Draw(overlay)
        d.rectangle((0,0,1080,260),fill=(12,7,24,220))
        d.text((65,75),("AUTO MIND" if horror else "VICE RADAR NEWS"),font=font(52),fill=accent)
        d.text((65,150),ep["label"],font=font(32),fill="white")
        d.rectangle((0,1300,1080,1920),fill=(12,7,24,220))
        caption=wrap(d,spoken,font(53),940)
        if d.multiline_textbbox((65,1390),caption,font=font(53),spacing=12)[3]>1740: raise ValueError("Caption overflow")
        d.multiline_text((65,1390),caption,font=font(53),fill="white",spacing=12)
        d.text((65,1780),("FICCIÓN · ILUSTRACIÓN IA" if horror else "ILUSTRACIÓN IA · NO GAMEPLAY"),font=font(30),fill=accent)
        frame=folder/f"frame-{i:02}.png"; Image.alpha_composite(im.convert("RGBA"),overlay).convert("RGB").save(frame)
        chunks=[np.asarray(a,dtype=np.float32) for _,_,a in voice(spoken,voice=voice_id,speed=speed) if a is not None]
        if not chunks: raise RuntimeError("Empty narration")
        audio=np.concatenate(chunks)
        if not np.isfinite(audio).all() or np.max(np.abs(audio)) < 0.001: raise RuntimeError("Invalid narration")
        audio=np.pad(audio,(1200,2400))
        wav=folder/f"{i}.wav"; sf.write(wav,audio,24000); duration=len(audio)/24000
        shot=folder/f"{i}.mp4"
        ff("-loop","1","-i",frame,"-i",wav,"-vf","scale=1200:2134,zoompan=z='min(1.05,1+on*0.0004)':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1080x1920:fps=30,setsar=1","-t",duration,"-c:v","libx264","-preset","veryfast","-pix_fmt","yuv420p","-c:a","aac","-ar","48000","-ac","2","-b:a","256k",shot)
        shots.append(shot.resolve()); manifest.append({"spoken":spoken,"prompt":prompt,"seed":seed,"duration":duration,"image":raw.name})
    listing=folder/"concat.txt"; listing.write_text("".join("file '"+str(s)+"'\n" for s in shots))
    dest=out/(ep["id"]+".mp4")
    joined=folder/"joined.mp4"
    ff("-f","concat","-safe","0","-i",listing,"-c","copy",joined)
    duration=float(sp.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=nw=1:nk=1",str(joined)]))
    sr=48000; t=np.arange(int(sr*duration))/sr
    music=sum(.006*np.sin(2*np.pi*f*t)*(.75+.25*np.sin(2*np.pi*.6*t+j)) for j,f in enumerate([55,82.41,110,164.81]))
    music*=np.minimum(1,t/.5)*np.minimum(1,np.maximum(0,(duration-t)/.7))
    bed=folder/"original-bed.wav"; sf.write(bed,music,sr)
    ff("-i",joined,"-i",bed,"-filter_complex","[0:a]asplit=2[v][side];[1:a][side]sidechaincompress=threshold=0.015:ratio=4[bed];[v][bed]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.8:LRA=7[a]","-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-ar","48000","-ac","2","-b:a","256k","-movflags","+faststart",dest)
    if not 25<=duration<=45: raise ValueError("Duration outside editorial target")
    sp.run(["ffmpeg","-v","error","-i",str(dest),"-f","null","-"],check=True)
    (out/(ep["id"]+".json")).write_text(json.dumps({"model":model,"scenes":manifest,"status":"review","voice_id":voice_id,"voice_speed":speed,"source":ep["source"],"growth_decision":ep.get("growth_decision"),"brand":ep.get("brand","VICE RADAR"),"format":ep.get("format","short")},ensure_ascii=False,indent=2))
