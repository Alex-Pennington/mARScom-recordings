"""Run the local software counterparts. The paired station checkout is read only."""
from pathlib import Path
import os,sys,json,subprocess as sp,shutil,time,threading,traceback,base64,tempfile,fcntl,contextlib,socket,struct
here=Path(__file__).resolve().parent
R=Path(os.environ.get('ROOT',here.parent)).resolve()
S=R/'release/station'; W=S/'apps/gale-web'; B=R/'build'; web=B/'film-web'
lane=int(os.getenv('LANE','0'))
if lane:web=B/f'film-web-{lane}'
label=sys.argv[1]; O=R/'production/takes'/sys.argv[2]
if lane and label in ('lqa','collective'):
    # Wait for the primary stand to finish any radio-timed case.
    reserved=(R/'production/.pair-lock').open('a')
    fcntl.flock(reserved.fileno(),fcntl.LOCK_EX)
lock=(R/'production'/('.pair-lock'+(str(lane) if lane else ''))).open('a')
fcntl.flock(lock.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
O.mkdir(parents=True,exist_ok=False); (O/'frames').mkdir()
os.environ.update(GALE_NO_TABLE='1',TAKE_DIR=str(O),TMPDIR=str(R/'scratch'),HOME=str(R/'scratch/home'),GALE_CHROME='/usr/bin/chromium')
Path(os.environ['HOME']).mkdir(exist_ok=True)
tempfile.tempdir=os.environ['TMPDIR']
sys.path[:0]=[str(S/'tests'),str(S/'tools'),str(here)]
import rt_stand as rt, agent_walk as aw
if lane:
    # A second local pair can film a different test, with separate ports, multicast groups and browsers.
    for spec in rt.STATIONS:
        for k in ('api','web','rtp','modem','ale','s5066','s5066rec','chan'):
            spec[k]+=lane*8000
        spec['group']=spec['group'].replace('.85.',f'.{85+lane}.')
    rt.PORTS=sorted(set.union(*(set(rt.station_ports(s)) for s in rt.STATIONS)))
# Reuse only the suite's private Phase 8 local fixture adapter. Do not invoke its hardwired pair test.
helper=(R/'release/mARScom-audit/phase8/stand.py').read_text()
import subprocess,signal
exec(helper[helper.index('class LocalUnits'):helper.index('def run(stand):')])
LocalUnits.active=lambda self:[k for k,p in self.running.items() if p.poll() is None]
rt.Units=LocalUnits;rt.Station.build=configure;rt.systemd_user_ok=lambda:True
web.mkdir(exist_ok=True)
for f in ['kiosk','dist','src','sheets','lang','node_modules','package.json','playwright.roundtrip.config.ts','plans']:
    if not (web/f).is_symlink(): (web/f).symlink_to(W/f)
suite=web/'e2e-roundtrip'
shutil.copytree(W/'e2e-roundtrip',suite,dirs_exist_ok=True)
shutil.copy2(here/'watch.ts',suite)
for f in suite.glob('*.spec.ts'): f.write_text("import {observe} from './watch';observe();\n"+f.read_text())
f=suite/'station.ts'
f.write_text("import {observeBrowser} from './watch';\n"+f.read_text().replace("const page = await (await browser.newContext", "observeBrowser(browser); const page = await (await browser.newContext"))
assert 'observeBrowser(browser)' in f.read_text()
f.write_text(f.read_text().replace('    await this.page.keyboard.type(t);',(here/'typing.txt').read_text()))
aw.GALE_WEB=str(web)
loglock=threading.Lock()
def event(**kw):
    with loglock,(O/'events').open('a') as f: print(json.dumps(dict(ms=int(time.time()*1000),**kw)),file=f)
def say(*args,**kwargs):
    line=' '.join(str(x) for x in args);print(line,flush=True);event(note=line[:600])
def check(name,ok,detail=''):
    say(('PASS ' if ok else 'FAIL ')+name+' '+str(detail))
    summary['phases'].append(dict(name=name,result='pass' if ok else 'fail',steps=[dict(label=name,result='pass' if ok else 'fail',evidence=[str(detail)])]))
def snap(c,why=''):
    try:
        url=c.url
        info=c.eval("""(()=>({screen:document.querySelector('[data-testid=screen-id]')?.textContent,q:document.querySelector('[data-testid=confirm]')?.textContent?.slice(0,160),text:document.body.innerText.slice(0,2000)}))()""")
        if not info or not info.get('screen'):return
        fn='frames/'+str(time.time_ns())+'.jpg'
        shot=c.call('Page.captureScreenshot',{'format':'jpeg','quality':96})
        (O/fn).write_bytes(base64.b64decode(shot['data']))
        event(url=url,id=str(id(c)),source='cdp',why=why,f=fn,**info)
        c.last=time.time()
    except Exception as e:event(note='Capture: '+str(e)[:200])
orig_open=aw.BrowserCDP.open
def open_c(c):
    orig_open(c)
    c.call('Emulation.setDeviceMetricsOverride',dict(width=1280,height=720,deviceScaleFactor=1,mobile=False))
    c.last=0
aw.BrowserCDP.open=open_c
orig_do=aw.KioskHome.do
def observed(self,req):
    c=self.cdp
    if req['op']=='keys' and isinstance(c,aw.BrowserCDP):
        if time.time()-c.last>.5:snap(c,'before')
        for k in req['keys']:
            event(url=c.url,source='cdp',id=str(id(c)),key=k)
            ans=orig_do(self,dict(req,keys=[k]))
            snap(c,'key')
        return ans
    result=orig_do(self,req)
    if isinstance(c,aw.BrowserCDP) and time.time()-c.last>1.5:snap(c,'read')
    return result
aw.KioskHome.do=observed
def view(x,func=None):
    p=aw.StandIO(x.k,x.s['api'],x.s['web'],os.environ['GALE_CHROME'],str(O/'passive'),os.environ)
    try:
        aw.kiosk_ready(p.cdp,40);snap(p.cdp,'ready')
        if func:func(p)
        snap(p.cdp,'readback')
    finally:p.close()
def network():
    with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as s:
        s.connect((rt.STATIONS[0]['group'],rt.STATIONS[0]['rtp']))
        for _,name in socket.if_nameindex():
            try:
                raw=fcntl.ioctl(s.fileno(),0x8915,struct.pack('256s',name.encode()))
                if s.getsockname()[0]==socket.inet_ntoa(raw[20:24]):return name
            except OSError:pass
    raise RuntimeError('No local multicast')
class Live(rt.Stand):
    def up(self):
        self.taps=[]
        say('Bringing up',label,self.root)
        super().up()
        # A loaded desktop can stall the tap briefly. Only change the kernel queue size,
        # retaining the original receive clock and packet format in the project recorder.
        tap=O/'rtp_tap.py'
        tap.write_text((S/'tools/rtp_tap.py').read_text().replace("    s.bind(('', port))","    s.setsockopt(socket.SOL_SOCKET,socket.SO_RCVBUF,2*1024*1024)\n    s.bind(('', port))"))
        for x in self.st:
            k=x.k.upper()
            with (O/(k+'.rtp')).open('wb') as audio,(O/(k+'.err')).open('w') as err:
                self.taps.append(sp.Popen([sys.executable,'-IB',tap,x.s['group'],str(x.s['rtp']),network()],stdout=audio,stderr=err))
        (O/'stations.json').write_text(json.dumps(self.specs,indent=2))
        deadline=time.monotonic()+12
        while time.monotonic()<deadline and not all((O/(k+'.rtp')).stat().st_size>9800 for k in 'AB'):
            time.sleep(.1)
        assert all((O/(k+'.rtp')).stat().st_size for k in 'AB')
        say('Both RTP taps running')
    def close(self):
        for p in getattr(self,'taps',[]):p.terminate();p.wait(timeout=5)
        super().close()
        shutil.copytree(self.logdir,O/'logs',dirs_exist_ok=True)
        say('Units still running after teardown',len(self.units.active()))
        for x in self.st:
            for name in ['aplay.jsonl','priv/gale-rx.log','live/events.jsonl','live/status.json']:
                if Path(x.p(name)).exists():shutil.copy2(x.p(name),O/(x.k+'-'+Path(name).name))
rt.Stand=Live
core=str(B/'core/appliance-core');modem=str(B/'bin');rundir=str(O)
summary=aw._tier_summary('T1',label)
def setup(st):
    a,b=st.st
    env=dict(os.environ,GALE_RT_OUT=str(O/'walk'),GALE_RT_JSON=str(O/'report.json'),GALE_RT_SEND='ui',GALE_RT_RECEIPT='ui',GALE_RT_BOOK='1',GALE_RT_SERVICE=rt.SERVICE,GALE_RT_WAIT_MS='60000')
    for x,p in [(a,b),(b,a)]:
        prefix='GALE_'+x.k.upper()
        env.update({prefix:x.call,prefix+'_ADDR':rt.address(x.s),prefix+'_API':str(x.s['api']),prefix+'_URL':f"http://127.0.0.1:{x.s['web']}"})
        if label not in ('preflight','roundtrip'):
            assert x.api(cmd='book_put',name=rt.address(p.s),call=rt.address(p.s),kind='station',service=rt.SERVICE)['ok']
    return env
def run():
    if label=='follow':
        return aw.run_aqc_phase(summary,rundir,core,modem,say,{})
    if label=='rlsu':
        return aw.run_stand_phase(summary,rundir,core,modem,say,{'GALE_T1_RLSU':'1'},reply_windows=True)
    if label=='payload':
        return aw.run_payload_mode_phase(summary,rundir,core,modem,say,{})
    if label=='relay':
        return aw._run_stand_phase(summary,rundir,core,modem,say,{},reply_windows=True,relay=True)
    if label=='voice':
        import additional
        return additional.voice(sys.modules['__main__'])
    if label=='tx':
        # Upstream FakeFT897 has no BD opcode. Extend only the simulated peripheral with
        # the one-byte receive response recorded by tests/test_tx_read_leg.py.
        class ReceiveRadio(rt.FakeFT897):
            def _handle(self,f):
                if f[4]==0xBD and not self.mute:os.write(self.master,bytes([0xff]))
                else:super()._handle(f)
        rt.FakeFT897=ReceiveRadio
    st=Live(core,modem,str(W/'dist'),aqc=label=='collective',lqa=label in ('preflight','roundtrip','ale','lqa','scan','service','collective'),arq_audio=label in ('windows','standing','emcon','radio'),rlsu_modems=modem if label=='radio' else None)
    if label=='radio':st.check_gain=False
    try:
        if label=='collective':
            for x in st.st:x.aqc=False
        st.up()
        env=setup(st)
        a,b=st.st
        if label=='preflight':
            for x in st.st:
                status=x.api(cmd='status');test=sp.run([core,'--check-services',x.p('etc/services'),'--services-unlocked'],cwd=x.p('st','local'),capture_output=True,text=True)
                check(x.k+' API and service tables',status.get('ok') and test.returncode==0,test.stdout[-160:]+test.stderr[-160:])
                view(x)
                step,_,addr=aw.address_step(lambda req:rt.api_call(x.s['api'],req),rt.SERVICE,rt.address(x.s),'operator address')
                check(x.k+' identity and service address',step['result']=='pass',addr)
                check(x.k+' live modem and incoming RTP',x.live_status().get('received',0)>0,x.live_status()['received'])
            aw.run_frontend_case(summary,rundir,st,env,say)
        elif label=='roundtrip':
            res=sp.run([str(web/'node_modules/.bin/playwright'),'test','-c','playwright.roundtrip.config.ts','--grep',aw.STAND_TEST,'--timeout','400000'],env=env,cwd=web)
            result=json.loads((O/'walk/playwright.json').read_text())
            check('Two browser round trips',res.returncode==0 and result['ok'] and len(result['steps'])==20,result['steps'][-1])
        elif label=='ale':aw.run_ale_case(summary,rundir,st,env,str(O/'walk'),say)
        elif label=='windows':
            for rev in ((False,) if os.getenv('ONE_WAY')=='B' else (True,) if os.getenv('ONE_WAY')=='A' else (False,True)):aw.run_arq_case(summary,rundir,st,env,say,reply_windows=True,reverse=rev)
        elif label=='radio':
            # Attempt both independent directions even when one times out.
            import types,rlsu_leg
            env['GALE_T1_RLSU']='1'
            for rev in ((True,) if os.getenv('ONE_WAY')=='A' else (False,True)):
                aw.run_arq_case(summary,rundir,st,env,say,reply_windows=True,reverse=rev)
            for x in st.st:
                io=types.SimpleNamespace(api=lambda req,x=x:rt.api_call(x.s['api'],req))
                ok,said=rlsu_leg.ale_off_verify(io)
                check('Station '+x.k.upper()+' ALE answers off',ok,said)
        elif label=='standing':aw.run_standing_step_case(summary,rundir,st,env,say)
        elif label=='emcon':aw.run_emcon_step_case(summary,rundir,st,env,say)
        elif label=='lqa':
            import additional
            aw.run_lqa_case(summary,rundir,st,env,say)
            additional.service(sys.modules['__main__'],st)
        else:
            import additional
            additional.run(sys.modules['__main__'],st,env)
    finally:
        st.close()
        if not st.units.active():st.remove()
try:run()
except Exception:
    traceback.print_exc()
    summary['error']=traceback.format_exc()[-900:]
finally:
    summary['result']='pass' if summary['phases'] and not summary.get('error') and not summary['first_failure'] and all(p['result']=='pass' for p in summary['phases']) else 'fail'
    (O/'result.json').write_text(json.dumps(summary,indent=2,default=str))
    say(label,summary['result'],summary['first_failure'])
sys.exit(0 if summary['result']=='pass' else 1)
