"""Run the pinned Phase 8 pair checker with passive audio receivers and a browser observer."""
from pathlib import Path
import sys, os, runpy, signal, subprocess, shutil, tempfile, time, json, fcntl, socket
from unittest.mock import patch
here = Path(__file__).resolve().parent
root = here.parent
s = root/'release/station'
w = s/'apps/gale-web'
b = root/'build'
t = root/'takes'
out = t/sys.argv[1]
assert out.parent == t and not out.exists(), 'Use a new take name'
lock = (t/'.pair-lock').open('a')
fcntl.flock(lock.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
# The prepared Web build is served unchanged. Only the test runner loads an extra observer.
work = b/'observed-web'
work.mkdir(exist_ok=True)
for name in ['dist','src','sheets','lang','node_modules','package.json','playwright.roundtrip.config.ts']:
    if not (work/name).is_symlink(): (work/name).symlink_to(w/name)
suite = work/'e2e-roundtrip'
shutil.copytree(w/'e2e-roundtrip',suite,dirs_exist_ok=True)
spec = suite/'roundtrip.spec.ts'
spec.write_text("import './observer';\n" + spec.read_text())
shutil.copy2(here/'observer.ts',suite)
sys.path.insert(0,str(s/'tests'))
import rt_stand as rt
def nic():
    # The stand uses the default multicast interface with TTL 0.
    with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as sk:
        sk.connect((rt.STATIONS[0]['group'], rt.STATIONS[0]['rtp']))
        addr=sk.getsockname()[0]
        import struct
        for _,dev in socket.if_nameindex():
            try:
                info=fcntl.ioctl(sk.fileno(),0x8915,struct.pack('256s',dev.encode()))
                if socket.inet_ntoa(info[20:24])==addr:return dev
            except OSError:pass
    raise RuntimeError('No multicast route')
class Recorded(rt.Stand):
    def __init__(self,*args,**kwargs):
        self.taps=[]
        os.environ['TMPDIR']=tempfile.tempdir=str(root/'scratch')
        super().__init__(*args,**kwargs)
        print('Temporary fixture:',self.root,flush=True)
    def up(self):
        super().up()
        interface = nic()
        (out/'take.json').write_text(json.dumps(dict(start=time.time(),interface=interface,
            release=json.loads((root/'release/station-candidate.json').read_text()),stations=self.specs),indent=2))
        for station in self.specs:
            k=station['key'].upper()
            with (out/(k+'.rtp')).open('wb') as audio,(out/(k+'.log')).open('w') as log:
                self.taps.append(subprocess.Popen([sys.executable,'-IB',s/'tools/rtp_tap.py',station['group'],
                    str(station['rtp']),interface],stdout=audio,stderr=log))
        time.sleep(0.7)
        for k in 'AB':
            assert (out/(k+'.rtp')).stat().st_size>0,'No RTP packets at '+k
        print('Both taps receiving on',interface,flush=True)
    def close(self):
        for p in self.taps:
            p.terminate()
            p.wait(timeout=5)
        super().close()
        shutil.copytree(self.logdir,out/'stand-log',dirs_exist_ok=True)
        for x in self.st:
            for f in ['aplay.jsonl','air-status.json']:
                if Path(x.p(f)).exists(): shutil.copy2(x.p(f),out/(x.k+'-'+f))
runner = root/'release/mARScom-audit/phase8/stand.py'
sys.argv = [str(runner),*map(str,[s,b/'core/appliance-core',b/'bin',work,out]),'pair']
with patch.object(rt,'Stand',Recorded):
    runpy.run_path(str(runner),run_name='__main__')
