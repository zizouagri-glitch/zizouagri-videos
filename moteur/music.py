import numpy as np, wave, sys
def make(path, D, seed):
    sr=44100; n=int(sr*D); t=np.arange(n)/sr; out=np.zeros(n)
    progs=[[[261.63,329.63,392.0],[220.0,261.63,329.63],[174.61,220.0,261.63],[196.0,246.94,293.66]],
           [[293.66,369.99,440.0],[246.94,293.66,369.99],[196.0,246.94,293.66],[220.0,277.18,329.63]],
           [[196.0,246.94,293.66],[164.81,196.0,246.94],[130.81,164.81,196.0],[146.83,185.0,220.0]]]
    chords=progs[seed%3]; bpm=[96,100,92][seed%3]; beat=60/bpm; bar=beat*4
    pat=[[0,1,2,1,0,2,1,2],[0,2,1,2,0,1,2,1],[2,1,0,1,2,1,0,2]][(seed//3)%3]
    env=lambda x,a,r: np.clip(x/a,0,1)*np.exp(-np.maximum(x-a,0)/r)
    for k in range(int(D/bar)+1):
        ch=chords[k%4]; s0=k*bar; i0=int(s0*sr); i1=min(n,int((s0+bar)*sr))
        if i0>=n: break
        tt=t[i0:i1]-s0
        out[i0:i1]+=0.05*sum(np.sin(2*np.pi*f/2*tt)+0.3*np.sin(2*np.pi*f*tt) for f in ch)*np.minimum(1,np.minimum(tt/0.4,(bar-tt)/0.4))
        for j in range(8):
            f=ch[pat[j]]*2; st=s0+j*beat/2; a=int(st*sr); b=min(n,a+int(sr*0.6))
            if a>=n: break
            x=t[a:b]-st; out[a:b]+=0.09*np.sin(2*np.pi*f*x)*env(x,0.005,0.18)
    fo=int(1.5*sr); out[-fo:]*=np.linspace(1,0,fo)
    out=out/np.abs(out).max()*0.6; d=(out*32767).astype(np.int16)
    w=wave.open(path,'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(np.stack([d,d],1).tobytes()); w.close()
make(sys.argv[1], float(sys.argv[2]), int(sys.argv[3]))
