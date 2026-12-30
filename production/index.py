"""Publish a progress index of completed, verified chapters."""
import json,sys,hashlib,subprocess as sp,os
from pathlib import Path
from scenes import ROWS,fname
d=Path(__file__).resolve().parents[1]/'output/phase-D'
base='https://github.com/Alex-Pennington/mARScom-recordings/raw/refs/heads/main/output/phase-D/'
def clock(s):
    m,s=divmod(int(s+.5),60)
    return f'{m:02d}:{s:02d}'
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def streams(f):return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_chapters','-of','json',f]))
def check(f,frames=None):
    streams0=streams(f)
    v,a=streams0['streams'][:2]
    assert (v['codec_name'],v['width'],v['height'],v['r_frame_rate'])==('h264',1920,1080,'30/1')
    assert a['codec_name']=='aac' and a['channels']==2 and int(a['sample_rate'])==48000
    assert abs(float(a['duration'])-float(v['duration']))<.035
    if frames:assert int(v['nb_frames'])==frames
    return int(v['nb_frames'])
def update():
    entries=[];checks=[];n=0
    work=Path(os.getenv('ROOT',d.parents[1]))/'production'
    notes=[]
    final=d/'T6-software.mp4'
    for i,(slug,name,desc) in enumerate(ROWS,1):
        rel='chapters/'+fname(i)+'.mp4'
        f=d/rel
        if not f.exists():continue
        frames=check(f)
        checks.append(f'{sha(f)}  {rel}')
        link='['+name+']('+base+rel+')'
        outcome=json.loads((d/'checks'/(fname(i)+'.json')).read_text()).get('test_result')
        if not outcome:
            outcome=json.loads((work/'edits'/fname(i)/'edit.json').read_text())['result']
        if outcome not in ('pass','fixture','fixture and cleanup'):
            exceptions={
                8:'Both messages and receipts arrived. When B called A, the controllers logged unexpected acknowledgment timeouts in both directions.',
                11:'Station A’s first call timed out. A new pair completed the return call and delivered the message and receipt. Both attempts are shown.',
                18:'The group call received no response in the required slot. AnyCall and AllCall passed their silence checks.',
                21:'The call linked on the highest-ranked channel, QAF1. When the operator tried to release it, the station reported no active link. Cleanup passed.'}
            notes.append(f'- **{i:02} · {name}** — '+exceptions.get(i,outcome[0].upper()+outcome[1:]+'.'))
        entries.append(f'| {i:02} | {link} | '+(f'{clock(n/30)} | ' if final.exists() else '')+f'{clock(frames/30)} | {desc} |')
        n+=frames
    lines=['# T6 · Software-only sequence','']
    if final.exists():
        assert len(entries)==22 and check(final,n)==n
        lines+=[f'[**Full recording · {clock(n/30)}**]({base}T6-software.mp4) · [Storyboard](T6-storyboard.pdf) · [Chapter player](T6-review.html) · [Test results](test-results.json) · [Playback checks](verified.json) · [SHA-256](SHA256SUMS)','']
        lines+=['Download the full MP4 and `T6-review.html` into the same folder to browse the chapters, shots and audio cues offline. Open the HTML file in a recent browser. The standalone MP4 also contains chapter markers.','']
        for f in (final,d/'T6-storyboard.pdf',d/'T6-review.html',d/'T6-cover.jpg',d/'verified.json',d/'test-results.json'):checks.append(sha(f)+'  '+f.name)
    else:
        lines+=[f'**{len(entries)} of 22 chapters available** · Production in progress. The numbered files follow the [choice 6 sequence](https://github.com/Alex-Pennington/mARScom/tree/d51d166178b2969479f7b0eb7e64824db623d527).','']
    lines+=['The two stations use synthetic call signs. Modem signals play at their original speed, with station A on the left and station B on the right. In chapter 13, the original and decoded voices play through both channels. Short screens and prompts stay up longer for reading.','',
    'The software stand uses simulated radios, local processes and test service tables. Chapters marked **Offline fixture** show results from the named automated checks. Hardware installation, physical scanner performance, RF output, antenna loads and WWV synchronization remain outside this run.','']
    lines+=['[Production method and test coverage](../../production/) · [Source menu](https://github.com/Alex-Pennington/mARScom/blob/d51d166178b2969479f7b0eb7e64824db623d527/tools/harness_targets.json#L376)','']
    if notes:lines+=['## Test exceptions and retries','',*notes,'']
    lines+=['## Recordings','','| # | Chapter | '+('Start | ' if final.exists() else '')+'Length | What to watch for |','|---|---|'+('---|' if final.exists() else '')+'---|---|',*entries,'']
    for path in sorted((d/'checks').glob('*.json')):
        checks.append(sha(path)+'  checks/'+path.name)
    (d/'README.md').write_text('\n'.join(lines))
    (d/'SHA256SUMS').write_text('\n'.join(checks)+'\n')
if __name__=='__main__':update()
