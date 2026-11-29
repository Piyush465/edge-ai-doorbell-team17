"""Reproduce laptop evidence and compile-check optimized feature mathematics."""
import json,subprocess
from pathlib import Path
import numpy as np
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
from pipeline import *
def main():
    out=Path('results/offline');out.mkdir(parents=True,exist_ok=True)
    x=audio();q=unpack(pack(x));f=features(q);first=np.arange(len(f))*320;keep,ids,lab=labels(first,16000,480)
    np.savez_compressed(out/'laptop_reference.npz',features=f[keep],first_sample=first[keep],clip_id=ids,label=lab,source='NUMPY_REFERENCE_NOT_BOARD')
    result={'team':17,'samples':len(x),'payload_bytes_i16':len(pack(x)),'feature_frames':len(f),'labelled_frames':int(keep.sum()),'frames_per_class':dict(zip(*[a.tolist() for a in np.unique(lab,return_counts=True)])),'laptop_accuracy':classify(vectors(features(x)[keep],ids),vectors(features(x)[keep],ids)),'sqnr':{}}
    for cid,name in [(0,'word'),(120,'silence')]:
        a=get_clip(17,cid,16000,True)
        for fmt,s in [('i16',1),('i8',1),('i8',.25)]: result['sqnr'][f'{name}_{fmt}_{s}']=sqnr(a,unpack(pack(a,fmt,s),fmt,s))
    fig,axes=plt.subplots(3,1,figsize=(10,8))
    for ax,fs,aa in zip(axes,[48000,8000,8000],[False,False,True]):
        a=get_clip(17,120,fs,aa);freq=np.fft.rfftfreq(len(a),1/fs);mag=20*np.log10(np.maximum(abs(np.fft.rfft(a*np.hanning(len(a)))),1e-10));ax.plot(freq,mag);ax.set_title(f'Silence: {fs} Hz; anti-alias={aa}');ax.set_xlabel('Hz');ax.set_ylabel('dB amplitude')
    fig.tight_layout();fig.savefig(out/'aliasing.png');plt.close(fig)
    fig,axes=plt.subplots(3,2,figsize=(10,8))
    for ax,(cid,name) in zip(axes.flat,[(i*24,c) for i,c in enumerate(['on','off','stop','go','_unknown','_silence'])]):
        ax.imshow(features(q[cid*16000:(cid+1)*16000]).T,aspect='auto',origin='lower');ax.set_title(name)
    fig.tight_layout();fig.savefig(out/'logmel_classes.png');plt.close(fig)
    # Compile the actual header, not a Python approximation of the firmware.
    source='''#include <cstdio>\n#include "doorbell_board_starter/features.h"\nint main(){FeaturePipeline p;FeatCfg c;if(!p.begin(c))return 2;float x[480],o[40];while(fread(x,4,480,stdin)==480){p.compute(x,o);fwrite(o,4,40,stdout);}return 0;}'''
    Path('tests/host_features.cpp').write_text(source)
    subprocess.run(['g++','-O2','-std=c++11','-I.','tests/host_features.cpp','-o','tests/host_features'],check=True)
    frames=np.lib.stride_tricks.sliding_window_view(q,480)[::320].astype('<f4')
    run=subprocess.run(['tests/host_features'],input=frames.tobytes(),capture_output=True,check=True)
    cpp=np.frombuffer(run.stdout,'<f4').reshape(-1,40);err=abs(cpp-f);result['host_cpp_vs_numpy_max_db']=float(err.max());result['host_cpp_vs_numpy_mean_db']=float(err.mean());assert err.max()<.05
    (out/'measurements.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
if __name__=='__main__':main()
