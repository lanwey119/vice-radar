"""Re-use a single official OIDN CPU filter across the shot."""
import os,ctypes as C,sys,time
from pathlib import Path
import numpy as np
from PIL import Image
D=Path(__file__).parent
P=Path(os.environ.get('OIDN_LIB_DIR',D/'oidn-local/oidn-2.4.1.x86_64.linux/lib'))
L=C.CDLL(str(P/'libOpenImageDenoise.so.2'))
def sig(n,args,ret=None):
 f=getattr(L,n);f.argtypes=args;f.restype=ret;return f
ptr=C.c_void_p; sz=C.c_size_t; i=C.c_int; st=C.c_char_p
new=sig('oidnNewDevice',[i],ptr)
set_device_int=sig('oidnSetDeviceInt',[ptr,st,i])
commit_device=sig('oidnCommitDevice',[ptr])
err=sig('oidnGetDeviceError',[ptr,C.POINTER(st)],i)
flt=sig('oidnNewFilter',[ptr,st],ptr)
set_image=sig('oidnSetSharedFilterImage',[ptr,st,ptr,i,sz,sz,sz,sz,sz])
set_bool=sig('oidnSetFilterBool',[ptr,st,C.c_bool])
commit_filter=sig('oidnCommitFilter',[ptr])
execute=sig('oidnExecuteFilter',[ptr])
release_filter=sig('oidnReleaseFilter',[ptr])
release_device=sig('oidnReleaseDevice',[ptr])
dev=new(1)
def check():
 m=st();c=err(dev,C.byref(m))
 if c:raise RuntimeError(m.value.decode() if m.value else f'OIDN error {c}')
check()
set_device_int(dev,b'numThreads',int(os.environ.get('OIDN_THREADS','3')))
commit_device(dev);check()
single='--still' in sys.argv
paths=[(D/'prueba-1.png',D/'cerrojo-HD-limpio.png')] if single else [(D/'frames'/f'cerrojo-{k:04d}.png',D/'clean'/f'cerrojo-{k:04d}.png') for k in range(1,97)]
paths[0][1].parent.mkdir(exist_ok=True)
h,w=(1280,720) if single else (768,432)
a=np.empty((h,w,3),dtype=np.float32);b=np.empty_like(a)
f=flt(dev,b'RT');check()
set_bool(f,b'srgb',True)
set_image(f,b'color',a.ctypes.data,3,w,h,0,0,0)
set_image(f,b'output',b.ctypes.data,3,w,h,0,0,0)
commit_filter(f);check()
try:
 timeout=time.monotonic()+360
 for n,(src,o) in enumerate(paths,1):
    if o.is_file() and not single:continue
    while True:
        try:
            a[:]=np.asarray(Image.open(src).convert('RGB'),dtype=np.float32)/255
            break
        except (OSError,FileNotFoundError):
            if time.monotonic()>timeout:raise
            time.sleep(.25)
    execute(f);check()
    im=Image.fromarray(np.uint8(np.clip(np.round(b*255),0,255)))
    temp=o.with_suffix('.tmp');im.save(temp,format='PNG',compress_level=2);temp.replace(o)
    if n%16==0:print('Limpios:',n,flush=True)
finally:
 release_filter(f);release_device(dev)
