"""Read the actual T6 tap record format. Place RTP on a common time axis using the sender sample clock."""
import json, struct, sys, wave
from pathlib import Path
import numpy as np
HZ=48000
def data(path):
    with path.open('rb') as f:
        rows=[]
        while head:=f.read(16):
            assert len(head)==16
            wall,tick,seq,size=struct.unpack('>dIHH',head)
            buf=f.read(size)
            assert len(buf)==size==960
            rows.append((wall,tick,seq,buf))
    assert len(rows)>100
    wall,tick,seq,buf=zip(*rows)
    offset=(np.array(tick,dtype=np.int64)-tick[0])%(1<<32)
    assert np.all(np.diff(offset)==480) and np.all(np.diff(seq)%65536==1),'Packet discontinuity'
    zero=np.percentile(np.array(wall)-offset/HZ,5)-.01
    samples=np.frombuffer(b''.join(buf),dtype='>i2').astype('<i2')
    # Identify activity using the stand's known +-24 quiet interval, merge short within-burst gaps.
    active=np.flatnonzero((np.abs(samples.astype('i4')).reshape(-1,480)>30).any(axis=1))
    bursts=[[round(zero+v[0]/100,4),round(zero+(v[-1]+1)/100,4)] for v in np.split(active, np.where(np.diff(active)>20)[0]+1) if len(v)]
    return samples,dict(start=zero,packets=len(rows),peak=int(abs(samples.astype(float)).max()),bursts=bursts)
def writewav(file,data):
    with wave.open(str(file),'wb') as w:
        w.setparams((1 if data.ndim==1 else data.shape[1],2,HZ,0,'NONE',''))
        w.writeframes(data.astype('<i2').tobytes())
def read(take):
    return [json.loads(l) for l in (take/'events.jsonl').read_text().splitlines()]
def main(take):
    rows=read(take)
    snaps=[r for r in rows if r['kind']=='snap']
    origin=snaps[0]['ms']/1000
    print('Frames',len(rows),'snapshots',len(snaps),'start',origin)
    for i,r in enumerate(snaps):
        print('%2d %6.2f %s %-12s %-10s %-15s %s'%(i,r['ms']/1000-origin,r['side'],r.get('screen'),r.get('tab'),r['value'],str(r.get('q') or '')[:40]))
    meta={}
    for k in 'AB':
        x,m=data(take/(k+'.rtp'))
        meta[k]=m
        writewav(take/(k+'.wav'),x)
        print(k,m['packets'],'packets, peak',m['peak'],'bursts',[(round(a-origin,3),round(b-origin,3)) for a,b in m['bursts']])
    (take/'audio.json').write_text(json.dumps(meta,indent=2))
if __name__=='__main__':main(Path(sys.argv[1]))
