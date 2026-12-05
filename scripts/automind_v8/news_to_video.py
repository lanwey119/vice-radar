#!/usr/bin/env python3
"""Genera un MP4 de revisión a partir de un guion verificado. Nunca publica."""
import argparse, datetime as dt, hashlib, json, math, re, shutil, subprocess as sp
import tempfile, wave, array, sys
from pathlib import Path
from unicodedata import normalize
from urllib.parse import unquote, urlsplit
from functools import lru_cache

W,H,FPS=720,1280,24

PAUSED_TOPIC = re.compile(
    r"\b(?:g[\W_]*t[\W_]*a|grand[\W_]*theft[\W_]*auto)"
    r"(?:[\W_]*(?:[iv]+|[0-9]+|online)(?:pc|ps[45]|xbox)?)?\b"
)


def contains_paused_topic(value):
    if isinstance(value, dict):
        return any(contains_paused_topic(child) for child in value.values())
    if isinstance(value, list):
        return any(contains_paused_topic(child) for child in value)
    if not isinstance(value, str):
        return False
    text = normalize("NFKC", unquote(value)).casefold().replace("_", " ")
    if PAUSED_TOPIC.search(text):
        return True
    if text.startswith("https://"):
        url = urlsplit(text)
        host = url.hostname or ""
        return (host == "rockstargames.com" or host.endswith(".rockstargames.com")) and (
            "vi" in url.path.split("/")
        )
    return False

def read_brief(path, now=None):
    now=now or dt.datetime.now(dt.timezone.utc)
    d=json.loads(path.read_text(encoding="utf-8"))
    def need(ok,msg):
        if not ok: raise ValueError(msg)
    def stamp(v):
        t=dt.datetime.fromisoformat(v)
        need(t.tzinfo is not None, "Las fechas deben incluir zona horaria.")
        return t
    def line(v,n):
        return isinstance(v,str) and bool(v.strip()) and len(v)<=n and all(c.isprintable() for c in v)
    need(re.fullmatch(r"[a-z0-9][a-z0-9-]{1,61}",d["id"]), "ID no válido.")
    need(line(d["subject"],22) and line(d["title"],92) and line(d["source_name"],47),"Título o fuente demasiado largos.")
    verified=stamp(d["verified_at"])
    deadline=stamp(d["expires_at"])
    need(verified<=now+dt.timedelta(minutes=5) and verified<deadline, "Fechas incoherentes.")
    need(now<deadline, "La noticia ha caducado. Revalida el dato antes de renderizar.")
    need(now-verified<=dt.timedelta(hours=48), "Verificación antigua. Comprueba las fuentes otra vez.")
    def public_url(s):
        if not isinstance(s,str) or not s.isprintable():return False
        p=urlsplit(s)
        return bool(p.scheme=="https" and p.hostname and not p.username and not p.password)
    need(isinstance(d["sources"],list) and 1<=len(d["sources"])<=5 and all(public_url(x) for x in d["sources"]),"Falta una fuente oficial HTTPS.")
    need(d.get("brand", "AUTO MIND") == "AUTO MIND", "AUTO MIND es la única marca activa en V8.")
    need(not contains_paused_topic(d), "GTA queda fuera de la producción V8.")
    need(isinstance(d["scenes"],list) and 3<=len(d["scenes"])<=7,"Prepara entre 3 y 7 escenas.")
    for i,s in enumerate(d["scenes"],1):
        need(line(s["heading"],38) and line(s["caption"],90) and line(s["voice"],170),f"Revisa textos de la escena {i}.")
        need(len(s["caption"].split())<=17,f"Acorta el subtítulo de la escena {i}.")
        need(isinstance(s["cards"],list) and 1<=len(s["cards"])<=2,f"Usa una o dos tarjetas por escena ({i}).")
        for card in s["cards"]:
            need(line(card["label"],27) and line(card["value"],30),f"Acorta la tarjeta de la escena {i}.")
            p=card.get("percent")
            need(p is None or (type(p) in (float,int) and 0<=p<=100),f"Porcentaje inválido ({i}).")
    return d

def voices(scenes, model, wave_path):
    from piper import PiperVoice, SynthesisConfig
    v=PiperVoice.load(str(model))
    cfg=SynthesisConfig(length_scale=1.05)
    now=0
    bounds=[]
    with wave.open(str(wave_path),"wb") as w:
        w.setparams((1,2,v.config.sample_rate,0,"NONE","not compressed"))
        sr=w.getframerate()
        w.writeframesraw(bytes(2*round(.08*sr)));now+=round(.08*sr)
        for j,s in enumerate(scenes):
            start=now/sr
            audio=b"".join(chunk.audio_int16_bytes for chunk in v.synthesize(s["voice"],syn_config=cfg))
            pcm=array.array("h");pcm.frombytes(audio)
            if sys.byteorder!="little":pcm.byteswap()
            nz=[i for i,val in enumerate(pcm) if abs(val)>=110]
            if not nz: raise ValueError(f"No se generó voz en la escena {j+1}.")
            a=max(0,nz[0]-round(.045*sr));b=min(len(pcm),nz[-1]+round(.055*sr)+1)
            pcm=pcm[a:b]
            fd=min(len(pcm)//2,round(.008*sr))
            for i in range(fd):
                pcm[i]=round(pcm[i]*i/fd);pcm[-1-i]=round(pcm[-1-i]*i/fd)
            if sys.byteorder!="little":pcm.byteswap()
            w.writeframesraw(pcm.tobytes());now+=len(pcm)
            end=now/sr
            if end-start<1.10 or end-start>8.5 or len(s["caption"])/(end-start)>28:
                raise ValueError(f"El subtítulo {j+1} no cabe en la voz ({end-start:.2f} s).")
            w.writeframesraw(bytes(2*round(.15*sr)));now+=round(.15*sr)
            bounds.append((start,end))
        w.writeframesraw(bytes(2*round(1.05*sr)));now+=round(1.05*sr)
    return bounds,math.ceil(now/sr*FPS)/FPS

def render(brief, bounds, dur, args, wav, mp4):
    from PIL import Image,ImageDraw,ImageFont
    @lru_cache(None)
    def font(n):
        return ImageFont.truetype(str(args.font),n)
    bg=Image.new("RGB",(W,H)); p=bg.load()
    for y in range(H):
        for x in range(W):
            k=max(0,1-math.hypot((x-470)/670,(y-410)/760))
            p[x,y]=(8+int(13*k),13+int(19*k),29+int(24*k))
    mint,pink,grey,white="#65f9cf","#ff719a","#bac7dc","#f6faff"
    cmd=["ffmpeg","-v","error","-f","rawvideo","-pix_fmt","rgb24","-video_size",f"{W}x{H}","-framerate",str(FPS),"-i","-","-i",str(wav),"-vf","setsar=1","-c:v","libx264","-preset","fast","-crf","20","-pix_fmt","yuv420p","-af","loudnorm=I=-16:LRA=7:TP=-2","-c:a","aac","-b:a","128k","-ar","48000","-movflags","+faststart",str(mp4)]
    with sp.Popen(cmd,stdin=sp.PIPE) as enc:
        for i in range(round(dur*FPS)):
            t=i/FPS
            idx=max([0]+[j for j,(start,_) in enumerate(bounds) if t>=start-.08])
            a,b=bounds[idx]; s=brief["scenes"][idx]
            im=bg.copy();d=ImageDraw.Draw(im)
            def txt(x,y,text,n,color=white,width=530):
                while n>=18 and font(n).getlength(text)>width:n-=1
                if n<18:raise ValueError("Un rótulo no cabe.")
                d.text((x,y),text,fill=color,font=font(n),anchor="lt")
            for x in range(-360,1130,64):
                x+=int(t*12)%64
                d.line((x,0,x-380,H),fill="#192539")
            txt(55,123,"AUTO MIND",29,mint)
            txt(55,167,"CURIOSIDADES  /  ILUSTRACIÓN",19,grey)
            txt(49,228,brief["subject"],111)
            hue=mint if idx%2==0 else pink
            d.rectangle((55,365,605,369),fill=hue)
            txt(55,399,s["heading"],48)
            q=1-(1-max(0,min(1,(t-a+.08)/.38)))**3
            x=55+round(22*(1-q))
            for k,c in enumerate(s["cards"]):
                col=hue if k==0 else (pink if hue==mint else mint)
                y=482+k*170
                d.rounded_rectangle((x,y,x+530,y+147),radius=26,fill="#182840",outline=col,width=2)
                sky=c.get("sky")
                txt(x+22,y+21,c["label"],26,grey,width=338 if sky else 480)
                txt(x+22,y+62,c["value"],45,col,width=338 if sky else 480)
                if sky:
                    cx,cy=x+451,y+81+round(10*q)
                    warm=sky=="earth"
                    d.rounded_rectangle((x+385,y+20,x+511,y+127),radius=15,fill="#59312d" if warm else "#382933")
                    for r in range(43,3,-4):
                        k=1-r/43
                        rgb=(int(100+145*k),int(53+70*k),int(26+35*k)) if warm else (int(46+38*k),int(56+97*k),int(86+158*k))
                        d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=rgb)
                    d.ellipse((cx-9,cy-9,cx+9,cy+9),fill="#fff2b1" if warm else "#e2f5ff")
                    d.polygon([(x+386,y+119),(x+407,y+106),(x+428,y+112),(x+447,y+102),(x+471,y+104),(x+490,y+98),(x+509,y+111),(x+509,y+126),(x+386,y+126)],fill="#181b2d")
                if c.get("percent") is not None:
                    d.rounded_rectangle((x+22,y+122,x+500,y+132),radius=5,fill="#374660")
                    w=round(478*q*c["percent"]/100)
                    if w>=10:d.rounded_rectangle((x+22,y+122,x+22+w,y+132),radius=5,fill=col)
            if a-.08<=t<=b+.09:
                lines=[""]
                for word in s["caption"].split():
                    z=(lines[-1]+" "+word).strip()
                    if font(29).getlength(z)<=505:lines[-1]=z
                    else:lines.append(word)
                if len(lines)>3 or any(font(29).getlength(v)>505 for v in lines):
                    raise ValueError("El subtítulo no cabe en zona segura.")
                d.rounded_rectangle((49,872,610,1016),radius=16,fill="#090f20")
                for j,v in enumerate(lines):
                    d.text((330,944+round(34*(j-(len(lines)-1)/2))),v,font=font(29),anchor="mm",fill=white)
            d.rectangle((55,1065,598,1068),fill="#34435a")
            d.rectangle((55,1065,55+round((598-55)*t/dur),1068),fill=hue)
            txt(55,1091,"FUENTE: "+brief["source_name"],19,grey)
            enc.stdin.write(im.tobytes())
        enc.stdin.close()
        if enc.wait():raise ValueError("ffmpeg no pudo codificar el vídeo.")

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("brief",type=Path)
    p.add_argument("--out",type=Path)
    p.add_argument("--model",type=Path)
    p.add_argument("--font",type=Path, default=Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"))
    p.add_argument("--check-only",action="store_true")
    args=p.parse_args()
    try:
        if not args.check_only and args.model and any(
            "davefx" in path.stem.casefold() for path in (args.model, args.model.resolve())
        ):
            raise ValueError("El modelo DaveFX está retirado de la producción AUTO MIND.")
        d=read_brief(args.brief)
        if args.check_only:
            print("Formato y vigencia correctos; no sustituye la verificación editorial.")
            return 0
        if not args.model or not args.model.is_file() or not args.out or not args.font.is_file():
            raise ValueError("Indica --model, --out y una fuente --font existente.")
        if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
            raise ValueError("Necesitas ffmpeg y ffprobe en PATH.")
        out=args.out/d["id"]
        if out.exists():raise ValueError("Esa noticia ya tiene salida. Usa otro ID para una revisión.")
        args.out.mkdir(parents=True,exist_ok=True)
        with tempfile.TemporaryDirectory(prefix="radar-",dir=args.out) as temp:
            temp=Path(temp); wav=temp/"voice.wav"; mp4=temp/"video.mp4"
            bounds,duration=voices(d["scenes"],args.model,wav)
            if not 15<=duration<=45:raise ValueError(f"Duración {duration:.1f} s fuera de 15–45 s.")
            render(d,bounds,duration,args,wav,mp4)
            measured=json.loads(sp.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(mp4)]))
            sv=[x for x in measured["streams"] if x["codec_type"]=="video" and (x["width"],x["height"])==(W,H)]
            sa=[x for x in measured["streams"] if x["codec_type"]=="audio"]
            if not sv or not sa or abs(float(measured["format"]["duration"])-duration)>.17:
                raise ValueError("La exportación no coincide con la prueba de vídeo y audio.")
            sp.run(["ffmpeg","-v","error","-xerror","-i",str(mp4),"-f","null","-"],check=True)
            out.mkdir()
            review_video = out / "video-REVIEW.mp4"
            shutil.move(mp4, review_video)
            report={"status":"REVIEW_ONLY","title":d["title"],"sources":d["sources"],"verified_at":d["verified_at"],"expires_at":d["expires_at"],"duration_seconds":float(measured["format"]["duration"]),"width":W,"height":H,"sha256":hashlib.sha256(review_video.read_bytes()).hexdigest(),"cues":bounds,"missing":["escucha completa","revisión visual","revalidación editorial y permisos antes de publicar"]}
            (out/"revision.json").write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
            (out/"descripcion.txt").write_text(d["title"]+"\n\nFuentes:\n"+"\n".join(d["sources"])+"\n",encoding="utf-8")
        print(review_video)
        return 0
    except (KeyError,TypeError,AttributeError,ValueError,OSError,ImportError,sp.CalledProcessError) as e:
        print(f"No se produjo vídeo: {e}",file=sys.stderr)
        return 2

if __name__=="__main__":
    raise SystemExit(main())
