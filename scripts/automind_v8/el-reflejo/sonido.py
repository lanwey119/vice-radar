from pathlib import Path
import numpy as np,wave
D=Path(__file__).parent
sr=48000; dur=12
rng=np.random.default_rng(774)
t=np.arange(round(sr*dur))/sr
brown=np.cumsum(rng.standard_normal(len(t)))
brown=np.tanh(brown/55)*.007
x=np.column_stack([brown,brown])
x+=np.sin(2*np.pi*60*t)[:,None]*.004
def fill(start,clip,pan=0):
 i=round(start*sr);clip=clip[:len(x)-i]
 x[i:i+len(clip),0]+=clip*np.sqrt((1-pan)/2)
 x[i:i+len(clip),1]+=clip*np.sqrt((1+pan)/2)
def hit(start,amp,freq,pan,dist=.24):
 z=np.arange(round(sr*dist))/sr
 curve=(1-np.exp(-z*260))*np.exp(-z*18)
 fill(start,amp*curve*(.60*np.sin(2*np.pi*(freq*z-18*z*z))+.19*np.sin(2*np.pi*freq*2.83*z)+.27*rng.uniform(-1,1,len(z))),pan)
for st,a,f,p in [(1.13,.13,92,-.66),(2.28,.13,80,-.59),(5.10,.23,510,.64),(5.57,.18,460,.68),(7.13,.20,90,-.6),(8.2,.19,80,-.56),(8.99,.53,77,0),(9.05,.26,1240,.55),(10.73,.24,380,.7),(11.17,.23,416,.7)]:
 hit(st,a,f,p)
z=np.arange(round(sr*.60))/sr
fill(8.55,.09*np.sin(np.pi*z/.60)**2*np.sin(2*np.pi*(146*z+163*z*z)),.37)
env=np.minimum(1,t/.10)*np.minimum(1,(dur-t)/.12)
x*=env[:,None]
with wave.open(str(D/'espejo-fx.wav'),'wb') as w:
 w.setparams((2,2,sr,0,'NONE','not compressed'));w.writeframes(np.int16(np.clip(x,-1,1)*32767).tobytes())
