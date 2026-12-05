# REVIEW ONLY. This is a dated render, not a workflow or generic template.
# Requires Python with Pillow/numpy, ffmpeg and DejaVu Sans. Provide voz.wav
# alongside this script from the exact DaveFX/Piper English-name phonetic take
# below (length scale 0.96, sentence silence 0.25). Timings are baked;
# if the voice changes, remeasure and update every boundary before rendering.
# Ge te a seis tiene dos nominaciones. Pero solo en una deciden los fans.
# En Pléiers Vois, el público decide el cien por cien. Ge te a seis ya está en
# la segunda ronda. En el premio a juego del año, el jurado pesa un noventa
# por ciento y el público, un diez. Puedes votar en la segunda ronda hasta
# las tres de la madrugada del domingo, hora peninsular española.
# Do not publish this dated cut after 2026-12-06T02:00:00Z.
raise SystemExit("Borrador GTA archivado. La producción V8 admite únicamente AUTO MIND.")

from PIL import Image,ImageFont,ImageDraw
from functools import lru_cache
import math,subprocess as sp, wave,numpy as np
from pathlib import Path
import os
os.chdir(Path(__file__).parent)
W,H,FPS=720,1280,24
with wave.open('voz.wav','rb') as f:
    sr=f.getframerate(); samples=np.frombuffer(f.readframes(f.getnframes()),dtype='<i2').copy()
parts=[(.125,1.98),(2.62,4.40),(5.07,7.77),(8.34,10.05),(10.67,15.00),(15.67,20.72)]
cuts=[]; chunks=[]; pt=.11
chunks.append(np.zeros(round(pt*sr)))
for a,b in parts:
    x=samples[round(a*sr):round(b*sr)].astype(float)
    fd=round(sr*.007); x[:fd]*=np.linspace(0,1,fd); x[-fd:]*=np.linspace(1,0,fd)
    cuts.append((pt,pt+len(x)/sr))
    gap=.19
    chunks.extend([x,np.zeros(round(sr*gap))]); pt+=len(x)/sr+gap
dur=math.ceil((pt+1.4)*FPS)/FPS
y=np.concatenate(chunks+[np.zeros(round((dur-pt)*sr))])
# Quiet, original synth transients on card changes. No music or stock audio.
for t in [0,*[cuts[i][0]-.12 for i in [2,4,5]]]:
    z=np.arange(round(.16*sr))/sr; n=round(t*sr)
    y[n:n+len(z)]+=520*np.sin(2*np.pi*(515*z+655*z*z))*np.sin(np.pi*z/.16)**2*np.exp(-z*16)
with wave.open('mix.wav','wb') as f:
    f.setparams((1,2,sr,0,'NONE','not compressed'));f.writeframes(np.clip(y,-32768,32767).astype('<i2').tobytes())
@lru_cache(None)
def font(sz,bold=True):
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if bold else '')+'.ttf',sz)
bg=Image.new('RGB',(W,H))
p=bg.load()
for j in range(H):
    for i in range(W):
        v=max(0,1-math.hypot((i-450)/650,(j-430)/780))
        p[i,j]=(8+int(13*v),12+int(21*v),28+int(24*v))
pink='#ff719a'; green='#65f9cf'; grey='#adbed5'; white='#f5fbff'
caps=[
'GTA VI tiene dos nominaciones.','Pero solo en una\ndeciden los fans.',
'En Players’ Voice,\nel público decide el 100 %.','GTA VI ya está\nen la segunda ronda.',
'En Juego del Año,\nel jurado pesa un 90 %.','El público, un 10 %.',
'Puedes votar en la segunda ronda\nhasta las tres de la madrugada','del domingo, hora peninsular española.'
]
windows=[cuts[i] for i in range(4)]+[(cuts[4][0],cuts[4][0]+3.46),(cuts[4][0]+3.46,cuts[4][1]),(cuts[5][0],cuts[5][0]+3.53),(cuts[5][0]+3.53,cuts[5][1]+.2)]
out=sp.Popen(['ffmpeg','-hide_banner','-loglevel','warning','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i','mix.wav','-c:v','libx264','-preset','fast','-crf','20','-pix_fmt','yuv420p','-af','loudnorm=I=-16:LRA=7:TP=-2','-ar','48000','-c:a','aac','-b:a','160k','-movflags','+faststart','VICE-RADAR-GTA-VI-dos-votaciones.mp4'],stdin=sp.PIPE)
starts=[0]+[cuts[i][0]-.14 for i in [2,4,5]]
def txt(x,y,s,sz,col=white,bold=True):
    d.text((x,y),s,font=font(sz,bold),fill=col,anchor='lt')
def bar(x,y,width,t,frac,color):
    d.rounded_rectangle((x,y,x+width,y+23),radius=11,fill='#384660')
    w=round(width*frac*t)
    if w>=10:d.rounded_rectangle((x,y,x+w,y+23),radius=10,fill=color)
def card(x,y,w,h,accent):
    d.rounded_rectangle((x,y,x+w,y+h),radius=32,fill='#18253e',outline=accent,width=2)
for n in range(round(dur*FPS)):
    t=n/FPS; scene=sum(t>=s for s in starts)-1
    k=max(0,min(1,(t-starts[scene])/.34)); k=1-(1-k)**3
    im=bg.copy(); d=ImageDraw.Draw(im)
    for i in range(-400,1100,58): d.line((i+int(t*11)%58,0,i+int(t*11)%58-380,H),fill='#192539',width=1)
    txt(56,123,'VICE / RADAR',28,green);txt(56,164,'THE GAME AWARDS   /   04 DIC 2026',19,grey)
    txt(54,235,'GTA VI',113)
    d.rectangle((56,363,593,366),fill=pink if scene%2 else green)
    bx=56+round((1-k)*23)
    if scene==0:
        txt(56,393,'DOS VOTACIONES',43)
        for i,(label,sub,color) in enumerate([( 'PLAYERS’ VOICE','Premio del público',green),('JUEGO DEL AÑO','Premio principal · GOTY',pink)]):
            yy=487+i*149; card(bx,yy,535,126,color);txt(bx+25,yy+22,label,34); txt(bx+25,yy+75,sub,23,grey,False)
    elif scene==1:
        txt(56,393,'PLAYERS’ VOICE',45)
        card(bx,468,535,306,green);txt(bx+27,504,'100 % FANS',62,green);bar(bx+28,609,465,k,1,green);txt(bx+28,687,'GTA VI · RONDA 2 DE 3',30)
    elif scene==2:
        txt(56,393,'JUEGO DEL AÑO',45)
        card(bx,468,535,315,pink);txt(bx+28,505,'90 % JURADO',46,pink);bar(bx+28,570,465,k,.9,pink);txt(bx+28,642,'10 % FANS',38,green);bar(bx+28,710,465,k,.1,green)
    else:
        txt(56,393,'CIERRE · RONDA 2',44)
        card(bx,468,535,315,green);txt(bx+27,506,'DOMINGO 6 DIC',40);txt(bx+26,570,'03:00',85,green);txt(bx+29,686,'ESPAÑA PENINSULAR',30);txt(56,824,'thegameawards.com',27,grey)
    for j,(a,b) in enumerate(windows):
        if a-.09<=t<b:
            d.rounded_rectangle((50,900,609,1025),radius=18,fill='#0a1021')
            lines=caps[j].splitlines()
            for l,s in enumerate(lines):
                fs=30
                while font(fs).getlength(s)>511:fs-=1
                d.text((329,962+(l-(len(lines)-1)/2)*38),s,font=font(fs),fill=white,anchor='mm')
            break
    d.rectangle((56,1075,584,1078),fill='#344259')
    d.rectangle((56,1075,56+int(528*t/dur),1078),fill=green)
    txt(56,1100,'FUENTE: THE GAME AWARDS',19,grey)
    out.stdin.write(im.tobytes())
out.stdin.close()
if out.wait(): raise SystemExit('ffmpeg failed')
print('Cue windows:',windows,'duration',dur)
