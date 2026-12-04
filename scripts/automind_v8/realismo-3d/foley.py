"""Original 48 kHz stereo scene Foley; no narration or third-party assets."""
from pathlib import Path
import math,wave,numpy as np
D=Path(__file__).parent
sr=48000
T=np.arange(6*sr)/sr
rng=np.random.default_rng(5912)
x=np.zeros((len(T),2),dtype=float)
def noise_band(n,low,high):
    t=rng.standard_normal(n)
    f=np.fft.rfftfreq(n,1/sr)
    r=np.fft.rfft(t)*np.exp(-(f/high)**4)*(1-np.exp(-(f/low)**4))
    a=np.fft.irfft(r,n=n)
    return a/(np.std(a)+1e-8)
def add(start,z,pan=0):
    i=round(start*sr);z=z[:min(len(z),len(x)-i)]
    if not len(z):return
    x[i:i+len(z),0]+=z*np.sqrt((1-pan)/2)
    x[i:i+len(z),1]+=z*np.sqrt((1+pan)/2)
def strike(t,amp,metal=True,pan=.20):
    n=round(.25*sr);u=np.arange(n)/sr
    env=(1-np.exp(-u*600))*np.exp(-u*(24 if metal else 16))
    fs=(418,671,1097) if metal else (79,173,263)
    z=sum(a*np.sin(2*np.pi*f*u+ph) for a,f,ph in zip((.51,.27,.11),fs,(0,.3,.8)))
    z+=.18*noise_band(n,200,2500)
    add(t,amp*env*z,pan)
haze=noise_band(len(T),47,260)
add(0,.006*haze,0.06)
for t,g in [(.92,.10),(1.18,.13),(1.39,.15),(2.57,.26),(5.14,.11),(5.46,.08)]:
    strike(t,g,t<4,.24 if t<4 else -.2)
n=round(sr*.90);u=np.arange(n)/sr
slide=.055*noise_band(n,420,3100)*np.sin(np.pi*u/.90)**1.2*(.68+.19*np.sin(2*np.pi*23*u)+.13*np.sin(2*np.pi*45*u))
add(1.63,slide,.16)
n=round(sr*1.52);u=np.arange(n)/sr
phase=2*np.pi*(192*u+9*u*u+12*np.sin(5.4*u))
creak=.025*(np.sin(phase)+.42*np.sin(phase*1.58)+.31*noise_band(n,130,980))*np.sin(np.pi*u/1.52)**1.35
add(3.35,creak,-.37)
env=np.minimum(1,T/.10)*np.minimum(1,(6-T)/.22)
x*=env[:,None]
with wave.open(str(D/'cerrojo-foley.wav'),'wb') as w:
    w.setparams((2,2,sr,0,'NONE','not compressed')); w.writeframes((32767*np.clip(x,-1,1)).astype('<i2').tobytes())
