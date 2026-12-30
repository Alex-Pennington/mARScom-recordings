"""Join the verified video streams. Encode the original PCM timeline once to avoid per-clip AAC priming."""
from pathlib import Path
from index import d,sha,check,streams,update
from verify import verify,p,load
from scenes import fname,ROWS
import sys,subprocess as sp,wave,json,os
def mux():
    work=p/'master'
    work.mkdir(exist_ok=True)
    timeline=[';FFMETADATA1','title=mARScom · T6 software-only sequence','artist=mARScom']
    parts=['ffconcat version 1.0'];pos=0;stats=[]
    compact=os.environ.get('COMPACT')=='1'
    with wave.open(str(work/'stereo.wav'),'wb') as h:
        h.setparams((2,2,48000,0,'NONE',''))
        for i,(_,name,_) in enumerate(ROWS,1):
            info=verify(i)
            slug=fname(i)
            film=d/'chapters'/(slug+'.mp4')
            if compact and i==8:
                film=work/film.name
                check(film,info['frames'])
            start=pos
            n=info['frames']
            pos+=n
            with wave.open(str(p/'edits'/slug/'link.wav')) as wav:
                assert wav.getnframes()==1600*n
                h.writeframes(wav.readframes(n*1600))
            parts.extend([f"file '{film}'",f"duration {n/30:.9f}"])
            timeline+=['[CHAPTER]','TIMEBASE=1/30','START='+str(start),'END='+str(pos),f'title={i:02}  {name}']
            stats.append(dict(chapter=i,name=name,start_frame=start,frames=n,start=round(start/30,3),duration=round(n/30,3),
                              file=film.name,shots=info['shots'],link_intervals=len(info['link_audio']),sha256=info['sha256']))
            if 'speech_audio' in info:
                stats[-1]['speech_intervals']=len(info['speech_audio'])
    (work/'parts.txt').write_text('\n'.join(parts)+'\n')
    (work/'chapters.txt').write_text('\n'.join(timeline)+'\n')
    path=d/'T6-software.mp4'
    sp.run(['ffmpeg','-y','-v','error','-copyts','-f','concat','-safe','0','-i','parts.txt','-i','stereo.wav','-f','ffmetadata','-i','chapters.txt','-map','0:v:0','-map','1:a:0','-map_metadata','2','-map_chapters','2','-c:v','copy','-c:a','aac','-b:a','160k','-af','volume=-9dB','-movflags','+faststart',path],cwd=work,check=True)
    check(path,pos)
    chapters=streams(path)['chapters']
    assert len(chapters)==len(stats)
    for a,b in zip(chapters,stats):
        assert abs(float(a['start_time'])-b['start'])<.002
        assert b['name'] in a['tags']['title']
    assert path.stat().st_size<100*1024*1024
    audit=dict(file=path.name,frames=pos,seconds=round(pos/30,3),sha256=sha(path),fps=30,size=[1920,1080],sample_rate=48000,codec='H.264 / AAC',chapters=stats)
    if compact:
        audit['master_video_note']='Chapter 08 uses a smaller H.264 encode from the same original edit. The PCM audio and all shot times are unchanged.'
    (d/'verified.json').write_text(json.dumps(audit,indent=2)+'\n')
    print('Master',pos/30,'s',path.stat().st_size,'bytes')
if __name__=='__main__':mux()
