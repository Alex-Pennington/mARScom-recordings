"""Decode the consolidated movie, verify section timing and check the stereo track at every transition."""
from verify import load,p,d
from index import check,sha,update,streams
from pathlib import Path
import subprocess as sp, numpy as np,wave,json,sys
def review():
    f=d/'T6-software.mp4'
    meta=load(d/'verified.json')
    assert meta['sha256']==sha(f)
    check(f,meta['frames'])
    pts=sp.check_output(['ffprobe','-loglevel','error','-select_streams','v:0','-show_entries','packet=pts_time','-of','csv=p=0',f],text=True)
    times=np.sort(np.fromstring(pts,sep='\n'))
    assert len(times)==meta['frames']
    delta=float(abs(times-np.arange(len(times))/30).max())
    assert delta<.001,delta
    dest=p/'master/decoded.pcm'
    sp.run(['ffmpeg','-nostdin','-v','error','-xerror','-y','-threads','3','-i',f,'-map','0:v:0','-f','null','/dev/null','-map','0:a:0','-f','s16le',dest],check=True)
    view=np.memmap(dest,mode='r',dtype='<i2').reshape(-1,2)
    assert 0<=len(view)-meta['frames']*1600<1024
    values=[]
    voices=[]
    for item in meta['chapters']:
        name=Path(item['file']).stem
        offset=item['start_frame']*1600
        length=item['frames']*1600
        with wave.open(str(p/'edits'/name/'link.wav')) as w:source=np.frombuffer(w.readframes(length),'<i2').reshape(-1,2)
        chapter=load(d/'checks'/(name+'.json'))
        assert item['sha256']==sha(d/'chapters'/item['file'])==chapter['sha256']
        for cut in chapter.get('speech_audio',[]):
            a=cut['start_frame']*1600+cut['offset']
            b=a+cut['samples']
            r=min(np.corrcoef(source[a:b,k],view[offset+a:offset+b,k])[0,1] for k in (0,1))
            assert r>.97,(name,cut,r)
            voices.append(r)
        for cut in chapter['link_audio']:
            k='AB'.index(cut['receiver'])
            a=cut['start_frame']*1600;b=a+cut['frames']*1600
            r=np.corrcoef(source[a:b,k],view[offset+a:offset+b,k])[0,1]
            assert r>.90,(name,cut,r)
            values.append(r)
    meta['playback']=dict(chapters=len(streams(f)['chapters']),decoded_frames=len(times),max_timestamp_error_ms=round(delta*1000,6),
                          checked_audio_intervals=len(values),minimum_correlation_to_link=round(float(min(values)),6))
    assert len(voices)==4
    meta['playback'].update(checked_speech_intervals=len(voices),
                            minimum_correlation_to_speech=round(float(min(voices)),6))
    (d/'verified.json').write_text(json.dumps(meta,indent=2)+'\n')
    update()
    print(meta['playback'])
if __name__=='__main__':review()
