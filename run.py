"""Hardware runner. Outputs raw evidence; never substitutes simulations for board data."""
import argparse,json,zlib,time
from pathlib import Path
import numpy as np
from pipeline import audio,pack,unpack,features,labels,vectors,classify

def main():
    p=argparse.ArgumentParser();p.add_argument('action',choices=['capture','verify-flash','info']);p.add_argument('--port',required=True);p.add_argument('--baud',type=int,default=921600);p.add_argument('--set-baud',type=int);p.add_argument('--team',type=int,default=17);p.add_argument('--fs',type=int,default=16000);p.add_argument('--fmt',choices=['i16','i8','f32'],default='i16');p.add_argument('--scale',type=float,default=1);p.add_argument('--no-filter',action='store_true');p.add_argument('--seconds',type=int,default=144);p.add_argument('--speed',type=float,default=1);p.add_argument('--spp',type=int,default=320);p.add_argument('--store',choices=['none','sram','psram'],default='psram');p.add_argument('--no-features',action='store_true');p.add_argument('--skip',default='');p.add_argument('--win-ms',type=float,default=30);p.add_argument('--hop-ms',type=float,default=20);p.add_argument('--mfcc',type=int,default=0);p.add_argument('--save',action='store_true');p.add_argument('--out',default='results/final');a=p.parse_args()
    from board_link import Board
    b=Board(a.port,a.baud);out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
    try:
        if a.set_baud: b.set_baud(a.set_baud)
        info=b.info();print('INFO',info)
        if a.action=='info': return
        if a.action=='verify-flash':
            expected=(out/'payload.bin').read_bytes();got=b.dump('flash');e=zlib.crc32(expected);g=zlib.crc32(got)
            result={'expected_bytes':len(expected),'dump_bytes':len(got),'expected_crc':e,'dump_crc':g,'byte_equal':got==expected,'board_crc':b.crc('flash'),'info_after_replug':info}
            (out/'persistence.json').write_text(json.dumps(result,indent=2));print(result);assert got==expected,'Persistence mismatch';return
        if not 1<=a.seconds<=144: raise ValueError('seconds must be 1..144')
        x=audio(a.team,a.fs,not a.no_filter)[:a.fs*a.seconds];payload=pack(x,a.fmt,a.scale);(out/'payload.bin').write_bytes(payload)
        win=round(a.fs*a.win_ms/1000);hop=round(a.fs*a.hop_ms/1000);nfft=2**int(np.ceil(np.log2(win)));skip=tuple(int(i) for i in a.skip.split(',') if i)
        cfg=dict(fs=a.fs,win=win,hop=hop,nfft=nfft,mels=40,mfcc=a.mfcc)
        t=time.perf_counter();r=b.stream(payload,**cfg,fmt=a.fmt,scale=a.scale,feat=not a.no_features,store=a.store,speed=a.speed,samples_per_packet=a.spp,skip=skip);elapsed=time.perf_counter()-t
        arrays={k:v for k,v in r.items() if isinstance(v,np.ndarray)};np.savez_compressed(out/'capture.npz',**arrays)
        record={k:v for k,v in r.items() if not isinstance(v,np.ndarray)};record.update(settings=vars(a),feature_config=cfg,info=info,wall_seconds=elapsed,payload_crc=zlib.crc32(payload))
        board=r['board'];record['received_payload_Bps']=board['samples']*{'i16':2,'i8':1,'f32':4}[a.fmt]/max(board['ms']/1000,1e-9)
        record['packet_balance']=r['packets_sent']-board['frames_ok'];record['expected_packets']=(len(x)+a.spp-1)//a.spp
        record['zero_loss']=board['why']=='end' and board['frames_ok']==record['expected_packets'] and board['samples']==len(x) and all(board[k]==0 for k in ['bad_crc','bad_len','seq_gaps','dup','store_full','uart_errors']) and r['bad_crc_back']==0 and r['lost_features']==0
        record['zero_loss'] = record['zero_loss'] and r['duplicate_features']==0 and r['malformed_features']==0
        if not a.no_features:
            expected_first=np.arange(r['expected_features'])*hop
            record['zero_loss'] = bool(record['zero_loss'] and np.array_equal(r['first_sample'],expected_first) and np.array_equal(r['frame_numbers'],np.arange(r['expected_features'])))
        if a.store!='none': record['zero_loss']=bool(record['zero_loss'] and board['stored']==len(payload))
        (out/'record.json').write_text(json.dumps(record,indent=2))
        if not a.no_features and len(r['features']):
            first=r['first_sample'];keep,ids,lab=labels(first,a.fs,win,a.team)
            np.savez_compressed(out/'dataset.npz',features=r['features'][keep],label=lab,clip_id=ids,first_sample=first[keep],source='ESP32-S3',settings=json.dumps(vars(a)))
            record['frames_per_class']={str(k):int(v) for k,v in zip(*np.unique(lab,return_counts=True))};record['boundary_frames_excluded']=int((~keep).sum())
            q=unpack(payload,a.fmt,a.scale);ref=features(q,**cfg);idx=first//hop
            if np.any(first%hop) or np.any(idx>=len(ref)): raise ValueError('Board frame alignment invalid')
            delta=np.abs(r['features']-ref[idx]);record['same_quantised_mean_error']=float(delta.mean()) if delta.size else None;record['same_quantised_max_error']=float(delta.max()) if delta.size else None
            original=audio(a.team,a.fs,True)[:len(x)];orig=features(original,**cfg);difference=r['features']-orig[idx]
            np.savez_compressed(out/'comparison.npz',difference=difference,first_sample=first,per_band_mean_abs=np.abs(difference).mean(0),per_band_max_abs=np.abs(difference).max(0))
            record['original_mean_abs_difference']=float(np.abs(difference).mean());record['original_max_abs_difference']=float(np.abs(difference).max())
            record['difference_per_class']={str(c):{'mean_abs':float(np.abs(difference[keep][lab==c]).mean()),'max_abs':float(np.abs(difference[keep][lab==c]).max())} for c in np.unique(lab)}
            if a.seconds==144 and record['zero_loss']:
                kk,ii,ll=labels(np.arange(len(orig))*hop,a.fs,win,a.team);lv=vectors(orig[kk],ii);bv=vectors(r['features'][keep],ids)
                record['classifier_laptop']=classify(lv,lv);record['classifier_board']=classify(lv,bv)
            import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
            plt.figure(figsize=(10,4));plt.imshow(difference.T,aspect='auto',origin='lower',cmap='coolwarm');plt.colorbar(label='Board minus filtered laptop');plt.xlabel('Frame');plt.ylabel('Feature');plt.tight_layout();plt.savefig(out/'difference.png');plt.close()
        if not a.no_features:
            record['feature_math_pass']=record.get('same_quantised_max_error') is not None and record['same_quantised_max_error'] <= .05
        (out/'record.json').write_text(json.dumps(record,indent=2))
        if a.save:
            if not record['zero_loss'] or (not a.no_features and not record['feature_math_pass']): raise RuntimeError('Refusing final SAVE: loss accounting failed')
            record['save']=b.save();assert record['save']['crc']==zlib.crc32(payload)
        (out/'record.json').write_text(json.dumps(record,indent=2));print(json.dumps(record,indent=2))
    finally: b.close()
if __name__=='__main__': main()
