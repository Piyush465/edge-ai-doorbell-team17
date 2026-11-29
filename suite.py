"""Run repeatable mission sweeps; failures are recorded and do not become fake results."""
import argparse,subprocess,sys,json
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('mission',choices=['pipe','features','domain']);p.add_argument('--port',required=True);p.add_argument('--kind',choices=['usb','com'],required=True);p.add_argument('--baud',type=int,default=921600);a=p.parse_args()
base=[sys.executable,'run.py','capture','--port',a.port,'--baud',str(a.baud)]
jobs=[]
if a.mission=='pipe':
    for rate in ([115200,921600,2000000] if a.kind=='com' else [a.baud]):
        for fs,fmt in [(16000,'f32'),(16000,'i16'),(16000,'i8'),(8000,'i16'),(8000,'i8')]:
            for speed in [0,1]:
                for spp in ([8,64,320,1024] if speed==0 and fs==16000 else [320]):
                    jobs.append((f'{rate}_{fs}_{fmt}_{speed}_{spp}',['--set-baud',str(rate),'--fs',str(fs),'--fmt',fmt,'--speed',str(speed),'--spp',str(spp),'--seconds','3','--no-features','--store','none']))
elif a.mission=='features':
    for speed in [1,2,4,8,16,0]:
        for no in [False,True]:
            jobs.append((f'speed{speed}_off{no}',['--speed',str(speed),'--seconds','10','--store','none']+(['--no-features'] if no else [])))
    jobs.append(('25ms_10ms_mfcc',['--seconds','10','--win-ms','25','--hop-ms','10','--mfcc','13','--store','none']))
else:
    for name,extra in [('i16',[]),('i8_s1',['--fmt','i8']),('i8_s025',['--fmt','i8','--scale','.25']),('8k_no_filter',['--fs','8000','--no-filter'])]:jobs.append((name,extra))
root=Path('results')/a.mission/a.kind;root.mkdir(parents=True,exist_ok=True)
# BAUD persists until reset: reconnect at the last rate, not the original one.
current=a.baud
for name,args in jobs:
    cmd=base.copy();cmd[cmd.index('--baud')+1]=str(current)
    dest=root/name;cmd+=args+['--out',str(dest)];print('RUN',cmd,flush=True)
    r=subprocess.run(cmd,capture_output=True,text=True);dest.mkdir(parents=True,exist_ok=True);(dest/'console.txt').write_text(r.stdout+'\n'+r.stderr)
    if '--set-baud' in args: current=int(args[args.index('--set-baud')+1])
    if r.returncode:
        print('FAILED:',dest,'Reset board and inspect console before continuing.');sys.exit(r.returncode)
print('Completed',root)
