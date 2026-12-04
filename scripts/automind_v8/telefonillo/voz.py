import numpy as np, wave, sys
from pathlib import Path
from piper import PiperVoice,SynthesisConfig
here=Path(__file__).resolve().parent
model=Path(sys.argv[1]) if len(sys.argv)>1 else here.parent/'quality_audio/es_ES-davefx-medium.onnx'
v=PiperVoice.load(str(model))
sr=v.config.sample_rate;dur=20.0
s=[
(.51,"El telefonillo sonó a las tres."),
(2.61,"En la pantalla ponía «Casa»."),
(4.39,"Descolgué. Era mi propia voz."),
(6.84,"No cuelgues. Si dejas de oírme, ya estoy dentro."),
(10.27,"Entonces vi el cable. Estaba cortado."),
(13.13,"Volvió a sonar. Esta vez, detrás de mí."),
(17.27,"¿Te giras o sales corriendo?")
]
y=np.zeros(round(dur*sr));win=[]
def add(start,x):
 n=round(start*sr);x=x[:min(len(x),len(y)-n)]
 y[n:n+len(x)]+=x
for i,(st,text) in enumerate(s):
 voice=b''.join(x.audio_int16_bytes for x in v.synthesize(text,syn_config=SynthesisConfig(length_scale=1.03)))
 x=np.frombuffer(voice,dtype='<i2').astype(float)/32768
 n=np.flatnonzero(abs(x)>.0038);x=x[max(0,n[0]-round(.052*sr)):n[-1]+round(.064*sr)]
 if i==3:
  # Narrow the response in the handset without burying the words.
  a=np.fft.rfft(x);fr=np.fft.rfftfreq(len(x),1/sr)
  x=np.fft.irfft(a*((1-np.exp(-(fr/385)**5))*np.exp(-(fr/3300)**6)),n=len(x))*.88
 fade=round(.018*sr);x[:fade]*=np.linspace(0,1,fade);x[-fade:]*=np.linspace(1,0,fade)
 en=st+len(x)/sr
 if i+1<len(s) and en>s[i+1][0]-.06: raise SystemExit(f'Overlaps: {i} {en:.2f} {s[i+1][0]:.2f}')
 add(st,x*.83);win.append((st,en,text))
for start,loudness in [(0.01,.058),(0.245,.053),(12.48,.065),(12.72,.056)]:
 t=np.arange(round(.18*sr))/sr;env=np.sin(np.pi*t/.18)**2
 add(start,loudness*env*(np.sin(2*np.pi*635*t)+.47*np.sin(2*np.pi*816*t)))
rng=np.random.default_rng(1284)
for start,loudness,length in [(4.28,.071,.11),(11.94,.035,.10),(15.34,.075,.22),(16.01,.069,.25),(16.52,.083,.32)]:
 t=np.arange(round(length*sr))/sr;env=(1-np.exp(-t*170))*np.exp(-22*t)
 add(start,loudness*env*(.76*np.sin(2*np.pi*(113*t-34*t*t))+.17*rng.standard_normal(len(t))))
with wave.open(str(here/'mezcla.wav'),'wb') as w:
 w.setparams((1,2,sr,0,'NONE','not compressed'));w.writeframes(np.rint(y.clip(-1,1)*32767).astype('<i2').tobytes())
win[3]=(*win[3][:2],'«No cuelgues. Si dejas de oírme,\nya estoy dentro».')
win[5]=(*win[5][:2],'Volvió a sonar.\nEsta vez, detrás de mí.')
def ts(sec):
 h=int(sec*100+.5); mn,h=divmod(h,6000); ss,h=divmod(h,100); return f'0:{mn:02}:{ss:02}.{h:02}'
ass="""[Script Info]
ScriptType: v4.00+
PlayResX: 720
PlayResY: 1280
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,DejaVu Sans,35,&H00FFFFFF,&H000000FF,&H00101318,&H60101318,-1,0,0,0,100,100,0,0,1,3,1,2,43,103,263,1
Style: Hook,DejaVu Sans,35,&H00F3F4FC,&H000000FF,&H00101318,&H80101318,-1,0,0,0,100,100,0,0,3,7,0,8,42,110,117,1
Style: Brand,DejaVu Sans,20,&H00EDF3E9,&H000000FF,&H00000000,&H70000000,-1,0,0,0,100,100,1,0,1,2,1,7,47,105,66,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 1,0:00:00.00,0:00:20.00,Brand,,0,0,0,,AUTO MIND  /  FICCIÓN
Dialogue: 0,0:00:00.00,0:00:02.30,Hook,,0,0,0,,LLAMADA DESDE CASA
"""
for idx,(a,b,word) in enumerate(win):
 text=word.replace('\n',r'\N')
 end=min(b+.08,win[idx+1][0]-.08) if idx+1<len(win) else b+.08
 ass+=f'Dialogue: 2,{ts(max(0,a-.07))},{ts(end)},Sub,,0,0,0,,{text}\n'
(here/'texto.ass').write_text(ass)
print(win)
