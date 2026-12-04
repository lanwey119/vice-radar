from PIL import Image,ImageDraw,ImageFont
import numpy as np
from pathlib import Path
import math,sys,subprocess as sp,time
D=Path(__file__).parent
W,H,FPS,N=720,1280,16,192
Y,X=np.mgrid[0:H,0:W].astype('float32')
s=np.clip(Y/724,0,1)
a=s**1.19
sky=np.stack([20+(163-20)*a,18+(84-18)*a,30+(67-30)*a],axis=-1).astype('float32')
bands=np.exp(-((Y-519-14*np.sin(X*.008))/11)**2)+.55*np.exp(-((Y-352-16*np.sin(X*.013))/15)**2)
sky+=bands[:,:,None]*np.array([17,7,5],dtype='float32')
rng=np.random.default_rng(216)
grain=rng.normal(0,0.66,(H,W)).astype('float32')
dark=np.clip(((X-W*.49)/(W*.76))**2+((Y-H*.46)/(H*.84))**2,0,.60)
stars=[(rng.integers(10,710),rng.integers(42,330),rng.uniform(.2,.8)) for _ in range(25)]
def fnt(size,bold=True):
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if bold else '')+'.ttf',size)
fonts={i:fnt(i,i!=20) for i in [20,23,26,38,44,52]}
def render(source, t):
    surf=np.asarray(Image.open(source).convert('RGBA'),dtype='float32')
    alpha=surf[:,:,3:]/255.
    cx=394-44*t/12
    cy=431+104*t/12
    rr=(X-cx)**2+(Y-cy)**2
    halo=np.exp(-rr/(2*58**2)); inner=np.exp(-rr/(2*24**2)); ambient=np.exp(-rr/(2*112**2))
    sky1=sky.copy()
    sky1=sky1*(1-.60*halo[:,:,None])+ambient[:,:,None]*np.array([2,10,26])+halo[:,:,None]*np.array([18,78,144])+inner[:,:,None]*np.array([36,43,59])
    disk=np.clip((8.8-np.sqrt(rr))/.65,0,1)
    sky1=sky1*(1-disk[:,:,None])+disk[:,:,None]*np.array([217,233,251])
    for sx,sy,light in stars:
        sky1[sy,sx,:]+=light*50
    fg=surf[:,:,:3]*np.array([.92,.76,.76],dtype='float32')
    mist=.255*np.exp(-((Y-590)/105)**2)*(.73+.27*np.exp(-((X-cx)/215)**2))
    fg=fg*(1-mist[:,:,None])+mist[:,:,None]*sky1
    im=(fg*alpha+sky1*(1-alpha))*(1-.26*dark[:,:,None])+grain[:,:,None]
    im=Image.fromarray(np.uint8(np.clip(im,0,255)))
    d=ImageDraw.Draw(im)
    d.text((56,112),'AUTO MIND',font=fonts[26],fill='#faeee7')
    d.text((56,152),'RECREACIÓN 3D  /  MARTE',font=fonts[20],fill='#dbc1bb')
    if t<3.65:
        d.multiline_text((56,227),'EL ATARDECER\nAZUL DE MARTE',font=fonts[52],fill='#fff5ee',spacing=3,stroke_width=1,stroke_fill='#181526')
    data=[(.23,3.38,('En el planeta rojo, el','atardecer puede verse azul.')),(3.68,7.18,('El polvo fino hace que el azul','destaque justo alrededor del Sol.')),(8.20,11.9,('Fíjate en el halo azul','justo al borde del Sol.'))]
    for start,end,lines in data:
        if start<=t<end:
            d.rounded_rectangle((47,899,614,1031),radius=15,fill='#1d1923')
            for j,line in enumerate(lines):
                d.text((73,931+j*36),line,font=fonts[26],fill='#fff6ed')
    d.text((56,1105),'FUENTE CIENTÍFICA: NASA / JPL',font=fonts[20],fill='#f0ded0',stroke_width=1,stroke_fill='#39272a')
    return im

if '--proof' in sys.argv:
    render(D/'marte-proof.png',5.5).resize((405,720)).save(D/'composicion-dora.jpg',quality=91)
else:
    # Render continues while Blender writes the PNGs. Wait for the next file or last-frame completion.
    cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf','fps=24,setsar=1','-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p','-an','-movflags','+faststart',str(D/'marte-3d-dora-base.mp4')]
    with sp.Popen(cmd,stdin=sp.PIPE) as p:
        for i in range(1,N+1):
            frame=D/'frames'/f'rock-{i:04d}.png'
            until=time.monotonic()+180
            while True:
                try:
                    im=render(frame,(i-1)/FPS); break
                except OSError:
                    if time.monotonic()>until: raise
                    time.sleep(.25)
            p.stdin.write(im.tobytes())
        p.stdin.close()
        if p.wait()!=0: raise SystemExit('ffmpeg failed')
