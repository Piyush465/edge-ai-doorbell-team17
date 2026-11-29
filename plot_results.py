"""Summarise measured pipe rates and integrity; no interpolation of missing runs."""
from pathlib import Path
import json,csv
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
rows=[]
for path in Path('results').rglob('record.json'):
    d=json.loads(path.read_text());s=d['settings'];b=d['board'];rows.append({'path':str(path),'baud':s['set_baud'] or s['baud'],'fs':s['fs'],'fmt':s['fmt'],'spp':s['spp'],'speed':s['speed'],'received_Bps':d['received_payload_Bps'],'zero_loss':d['zero_loss'],'avg_us':b['avg_us'],'max_us':b['max_us'],'gaps':b['seq_gaps']})
if not rows: raise SystemExit('No hardware records yet; run captures first.')
with open('results/summary.csv','w',newline='') as f:w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
for kind in ['com','usb']:
    selected=[r for r in rows if f'/pipe/{kind}/' in r['path'] and r['speed']==0 and r['spp']==320 and r['fs']==16000]
    if not selected:continue
    plt.figure(figsize=(8,4))
    for fmt in ['f32','i16','i8']:
        rr=sorted([r for r in selected if r['fmt']==fmt],key=lambda r:r['baud']);plt.plot([r['baud'] for r in rr],[r['received_Bps'] for r in rr],'o-',label=fmt)
    plt.xlabel('Configured baud (USB ignores it)');plt.ylabel('Received payload bytes/s');plt.title(kind);plt.legend();plt.tight_layout();plt.savefig(f'results/pipe_{kind}.png');plt.close()
print('Wrote results/summary.csv and available pipe plots')
