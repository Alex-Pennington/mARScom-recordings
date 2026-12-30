"""Decode both streams and compare every audio cut to the sample-clocked stereo source."""
from pathlib import Path
import sys,json,numpy as np,os,wave,subprocess as sp
from index import check,sha,d,streams
from scenes import fname,ROWS
p=Path(os.getenv('ROOT',d.parents[1]))/'production'
def load(f):return json.loads(f.read_text())
def verify(i):
    slug=fname(i)
    base=p/'edits'/slug
    spec=load(base/'edit.json')
    n=spec['frames']
    f=d/'chapters'/(slug+'.mp4')
    proof=d/'checks'/(slug+'.json')
    if proof.exists() and load(proof)['sha256']==sha(f):return load(proof)
    check(f,n)
    decoded=sp.check_output(['ffmpeg','-v','error','-xerror','-y','-threads','2','-i',f,'-map','0:v:0','-f','null','/dev/null','-map','0:a:0','-f','s16le','pipe:1'])
    x=np.frombuffer(decoded,'<i2').reshape(-1,2)
    frames=n*1600
    assert frames<=len(x)<frames+1024
    with wave.open(str(base/'link.wav')) as w:
        assert w.getnchannels()==2 and w.getframerate()==48000 and w.getnframes()==frames
        pcm=np.frombuffer(w.readframes(frames),'<i2').reshape(-1,2)
    peaks=[int(v) for v in np.max(np.abs(x),axis=0)]
    assert max(peaks)<31000
    cuts=[]
    speech=[]
    for s in spec['shots']:
        if s['kind']=='speech':
            start=s['first']*1600+s['offset']
            segment=slice(start,start+s['samples'])
            corr=min(np.corrcoef(pcm[segment,ch],x[segment,ch])[0,1] for ch in (0,1))
            assert corr>.97,(slug,s['num'],corr)
            speech.append(dict(start_frame=s['first'],frames=s['frames'],offset=s['offset'],
                               samples=s['samples'],stage=s['title'],sender=s['tx'],receiver=s['receiver'],
                               source_correlation=round(float(corr),5)))
            continue
        if s['kind']!='audio':continue
        k=s['rx'];ch='AB'.index(k)
        sl=slice(s['first']*1600,(s['first']+s['frames'])*1600)
        corr=np.corrcoef(pcm[sl,ch],x[sl,ch])[0,1]
        assert corr>.9,(slug,s['num'],corr)
        cuts.append(dict(start_frame=s['first'],frames=s['frames'],receiver=k,source_correlation=round(float(corr),5)))
    if not cuts:assert max(peaks)==0
    info=dict(chapter=i,title=ROWS[i-1][1],file=f.name,sha256=sha(f),frames=n,seconds=round(n/30,3),shots=len(spec['shots']),fps=30,size=[1920,1080],audio_hz=48000,decoded_peak=peaks,channels=['A receive','B receive'],link_audio=cuts)
    if i==13:
        assert len(speech)==4 and len(cuts)==2
        info['speech_audio']=speech
        info['channels']=['A receive and centered speech','B receive and centered speech']
    proof.parent.mkdir(exist_ok=True)
    proof.write_text(json.dumps(info,indent=2)+'\n')
    print('Verified',slug,len(cuts),'link intervals',flush=True)
    return info
if __name__=='__main__':
    for n in sys.argv[1:]:verify(int(n))
