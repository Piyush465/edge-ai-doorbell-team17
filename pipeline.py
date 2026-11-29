"""Numerical reference and dataset accounting. All times use original sample indices."""
import numpy as np
from team_audio import clip_list, get_clip
DTYPES={'f32':'<f4','i16':'<i2','i8':'i1'}
def quantise(x, fmt='i16', scale=1.):
    if scale<=0: raise ValueError('scale must be positive')
    if fmt=='f32': return np.asarray(x,dtype='<f4')
    b={'i16':16,'i8':8}[fmt]; qmax=2**(b-1)-1
    return np.clip(np.rint(np.asarray(x)/scale*qmax),-qmax-1,qmax).astype(DTYPES[fmt])
def pack(x,fmt='i16',scale=1.): return quantise(x,fmt,scale).tobytes()
def unpack(payload,fmt='i16',scale=1.):
    q=np.frombuffer(payload,DTYPES[fmt]).astype(np.float32)
    return q if fmt=='f32' else q*np.float32(1/(32767 if fmt=='i16' else 127))*np.float32(scale)
def audio(team=17,fs=16000,antialias=True):
    return np.concatenate([get_clip(team,i,fs,antialias=antialias) for i,_ in clip_list(team)])
def features(x,fs=16000,win=480,hop=320,nfft=512,mels=40,mfcc=0):
    if not 0<hop<=win<=nfft or nfft&(nfft-1): raise ValueError('invalid feature settings')
    x=np.asarray(x,dtype=np.float64)
    if len(x)<win: return np.empty((0,mfcc or mels))
    edges=700*(10**(np.linspace(2595*np.log10(1+20/700),2595*np.log10(1+fs/1400),mels+2)/2595)-1)
    f=np.arange(nfft//2+1)*fs/nfft
    w=np.maximum(0,np.minimum((f[None,:]-edges[:-2,None])/(edges[1:-1,None]-edges[:-2,None]),(edges[2:,None]-f[None,:])/(edges[2:,None]-edges[1:-1,None])))
    frames=np.lib.stride_tricks.sliding_window_view(x,win)[::hop]
    power=np.abs(np.fft.rfft(frames*np.hanning(win),n=nfft))**2/nfft
    out=10*np.log10(np.maximum(power@w.T,1e-10))
    if mfcc:
        q=np.arange(mfcc)[:,None];d=np.cos(np.pi*q*(2*np.arange(mels)+1)/(2*mels))*np.sqrt(2/mels);d[0]/=np.sqrt(2)
        out=out@d.T
    return out

def labels(first,fs,win,team=17):
    first=np.asarray(first,dtype=np.int64);ids=first//fs
    keep=(ids>=0)&(ids<144)&(ids==(first+win-1)//fs)
    labs=np.array([lab for _,lab in clip_list(team)])
    return keep,ids[keep],labs[ids[keep]]
def sqnr(x,y):
    e=np.mean((np.asarray(x,dtype=float)-y)**2);p=np.mean(np.asarray(x,dtype=float)**2)
    return float(10*np.log10(p/e)) if e else float('inf')
def vectors(feat,ids):
    return np.array([np.r_[feat[ids==i].mean(0),feat[ids==i].std(0)] for i in range(144)])
def classify(train_features,test_features):
    """Fixed stratified split, 16 train and 8 test clips per class; no frame leakage."""
    rng=np.random.default_rng(17);train=[];test=[]
    for c in range(6):
        a=rng.permutation(np.arange(c*24,(c+1)*24));train.extend(a[:16]);test.extend(a[16:])
    train=np.array(train);test=np.array(test);y=np.repeat(np.arange(6),24)
    mu=train_features[train].mean(0);sd=train_features[train].std(0);sd[sd<1e-12]=1
    z=(train_features-mu)/sd;cent=np.array([z[train[y[train]==c]].mean(0) for c in range(6)])
    pred=np.argmin(np.sum((((test_features[test]-mu)/sd)[:,None,:]-cent[None,:,:])**2,axis=2),axis=1)
    return {'accuracy':float(np.mean(pred==y[test])),'train_ids':train.tolist(),'test_ids':test.tolist(),'predictions':pred.tolist()}
