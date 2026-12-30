"""Distribute the local pilot and raw synthetic capture, with a minimal test evidence set."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import subprocess,json
root=Path(__file__).resolve().parent.parent
src=root/'pilot'
take=root/'takes/check'
out=root/'output'
z=out/'T1-capture-kit.zip'
with ZipFile(z,'w',ZIP_DEFLATED,compresslevel=2) as kit:
    for f in subprocess.check_output(['git','-C',src,'ls-files'],text=True).splitlines():
        kit.write(src/f,'pilot/'+f)
    for name in ['A.rtp','B.rtp','A.wav','B.wav','audio.json','events.jsonl','summary.json','take.json']:
        kit.write(take/name,'takes/check/'+name)
    walk=json.loads((take/'playwright.json').read_text())
    walk.pop('calls',None)
    kit.writestr('takes/check/playwright.json',json.dumps(walk,indent=2))
    for k in ['A','B']:
        for f in sorted((take/k).iterdir()):
            kit.write(f,'takes/check/'+k+'/'+f.name)
    for run in ['check','repeat']:
        path=root/'takes'/run
        for name in ['summary.json','audio.json','stand-log/a-air.log','stand-log/b-air.log']:
            kit.write(path/name,'evidence/'+run+'/'+name)
    for name in ['station-candidate.json','station-pins.txt']:
        kit.write(root/'release'/name,'evidence/'+name)
    for name in ['verified.json','edit.json','capture.txt']:
        kit.write(out/name,'evidence/'+name)
    kit.writestr('README.txt','Read pilot/README.md for playback, verification and capture instructions.\n')
with ZipFile(z) as kit:
    assert kit.testzip() is None
    print(len(kit.namelist()),'files',z.stat().st_size,'bytes')
