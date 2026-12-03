"""Generate original elevator sounds for the 10-second AUTO MIND preview."""
import sys
import wave
import numpy as np
from scipy.signal import butter, sosfilt
sr = 48000
t = np.arange(sr * 10) / sr
rng = np.random.default_rng(7)
noise = rng.standard_normal(t.shape)
rattle = sosfilt(butter(2, (160, 980), btype="bandpass", fs=sr, output="sos"), noise)
def bump(a,b):
    return np.sin(np.pi * np.clip((t-a)/(b-a), 0, 1))**2
def ring(at, amp, f, tau):
    dt = np.maximum(0,t-at)
    return amp * (t>=at) * (1-np.exp(-dt*650)) * np.exp(-dt/tau) * np.sin(2*np.pi*f*dt)
motor = .08*rattle+.021*np.sin(2*np.pi*(101*t+3.1*t*t))+.018*np.sin(2*np.pi*71*t)
fx = (bump(2.0,5.25)+.85*bump(8.65,9.88))*motor
fx += ring(.08,.095,910,.18)+ring(.08,.027,1228,.11)
fx += ring(5.15,.095,138,.12)+ring(5.15,.061,85,.22)
fx += ring(7.86,.13,76,.23)+ring(7.87,.056,128,.13)
fx += ring(9.78,.145,99,.13)+ring(9.78,.045,214,.048)
# The movement and impact cues are original synthesis; no samples or music.
with wave.open(sys.argv[1],"wb") as w:
    w.setparams((1,2,sr,0,"NONE","not compressed"))
    w.writeframes((np.clip(fx,-.99,.99)*32767).astype("<i2").tobytes())
