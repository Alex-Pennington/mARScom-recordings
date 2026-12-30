"""Check the muxed video and its 20 storyboard frames, audio timing and decoded channel assignment."""
from pathlib import Path
import subprocess as sp,json,sys,wave,hashlib
import numpy as np
from pypdf import PdfReader
out=Path(sys.argv[1])
edit=json.loads((out/'edit.json').read_text())
video=out/'T1-preview.mp4'
pdf=PdfReader(out/'T1-storyboard.pdf')
assert len(pdf.pages)==10
streams=json.loads(sp.check_output(['ffprobe','-v','error','-of','json','-show_streams',video]))['streams']
v,a=streams
assert v['codec_name']=='h264' and v['width']==1920 and v['height']==1080 and v['r_frame_rate']=='30/1'
assert int(v['nb_frames'])==edit['frames'] and abs(float(v['duration'])-edit['frames']/30)<.001
assert a['codec_name']=='aac' and a['channels']==2 and a['sample_rate']=='48000' and abs(float(a['duration'])-float(v['duration']))<.03
with wave.open(str(out/'T1-link.wav')) as w:
    wav=np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2)/32768
assert len(wav)==1600*edit['frames']
audio=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',video,'-map','0:a:0','-f','f32le','-']),'<f4').reshape(-1,2)[:len(wav)]
assert len(audio)==len(wav) and abs(audio).max()<.95
shots=edit['shots']
times=[s['first']+int(s['frames']*.72) for s in shots]
filter='select='+ '+'.join('eq(n\\,'+str(i)+')' for i in times)+',scale=960:540'
def images(src,filt):
    stream=sp.check_output(['ffmpeg','-v','error','-i',src,'-vf',filt,'-fps_mode','passthrough','-pix_fmt','rgb24','-f','rawvideo','-'])
    return np.frombuffer(stream,'u1').reshape((-1,540,960,3))
ref=images(out/'proof/%02d.png','scale=960:540')
frames=images(video,filter)
assert len(ref)==len(frames)==20
stats={'duration':float(v['duration']),'frames':int(v['nb_frames']),'resolution':[1920,1080],'sample_rate':48000,'channels':['A receive','B receive'],'muxed_gain_db':-9,'transmissions':[]}
for j,s in enumerate(shots):
    assert s['title'] in pdf.pages[j//2].extract_text()
    err=np.mean(np.abs(ref[j].astype(float)-frames[j]))
    assert err<7,(j,err)
    if not s['tx']:continue
    ch=int(s['tx']=='A')
    sl=slice(s['first']*1600,(s['first']+s['frames'])*1600)
    corr=np.corrcoef(wav[sl,ch],audio[sl,ch])[0,1]
    assert corr>.98 and abs(audio[sl,1-ch]).max()<.005,(j,corr)
    w=np.flatnonzero(abs(audio[sl,ch])>.01)/48000 + s['first']/30
    stats['transmissions'].append(dict(source=s['tx'],receive='AB'[ch],channel=['left','right'][ch],first_s=round(float(w[0]),3),last_s=round(float(w[-1]),3),correlation=round(float(corr),6)))
stats['hashes']={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [video,out/'T1-link.wav',out/'T1-storyboard.pdf']}
(out/'verified.json').write_text(json.dumps(stats,indent=2)+'\n')
print(json.dumps(stats,indent=2))
