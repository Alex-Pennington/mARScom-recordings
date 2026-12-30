"""Additional software-only parts of the choice 6 walk."""
import os,sys,json,subprocess as sp,shutil,types
from contextlib import ExitStack
from pathlib import Path

def voice(c):
    os.environ['PATH']=str(c.B/'voice/usr/bin')+':'+os.environ['PATH']
    import voice_stand_test as v
    source=c.O/'clip.wav'
    sp.run(['ffmpeg','-loglevel','error','-f','lavfi','-i','flite=text=Software test. Station check.:voice=slt','-ar','8000',str(source)],check=True)
    # Save the same PCM received by the stock kiosk playback check, without any extra API calls.
    import wave,hashlib
    check_audio=v.check_audio
    original_pcm=v.voice_leg.far_speech
    def observe(receiver,clip,expected,expected_mode,profile=None):
        station=receiver.k.upper()
        def preserve(ask,clip_id,*args,**kw):
            pcm=original_pcm(ask,clip_id,*args,**kw)
            if pcm:
                with wave.open(str(c.O/f'playback-{station}.wav'),'wb') as out:
                    out.setparams((1,2,8000,0,'NONE','not compressed'))
                    out.writeframes(pcm)
                print('Saved receiver',station,clip_id,len(pcm)//2,'samples',hashlib.sha256(pcm).hexdigest())
            return pcm
        v.voice_leg.far_speech=preserve
        try:
            return check_audio(receiver,clip,expected,expected_mode,profile)
        finally:
            v.voice_leg.far_speech=original_pcm
    v.check_audio=observe
    old=v.run_kiosks
    def save(args,stand,clip,profile):
        (c.O/'sent.c2').write_bytes(clip)
        try: return old(args,stand,clip,profile)
        finally:
            for f in ['roundtrip/voice-t1.json','voice-kiosk.json']:
                p=Path(stand.root)/f
                if p.exists():shutil.copy2(p,c.O/p.name)
    v.run_kiosks=save
    sys.argv=['voice_stand_test.py','--core',c.core,'--modem-bin',c.modem,'--web-root',str(c.W/'dist'),'--source',str(source),'--kiosk',str(c.web),'--decoder',shutil.which('c2dec')]
    try:
        v.main()
    finally:
        v.check_audio=check_audio
        v.run_kiosks=old
    c.check('Bidirectional Codec2 700C through the kiosks',json.loads((c.O/'voice-t1.json').read_text())['ok'])

def service(c,st):
    import lqa_service_leg as ls
    a,b=st.st
    for x,peer in [(a,b),(b,a)]:
        io=types.SimpleNamespace(station=x.k,api=lambda q:x.api(**q))
        rc=ls.station_check(io,c.rt.SERVICE,c.rt.address(peer.s),c.say)
        c.say('LQA database read',x.k,rc)
        if rc==0:c.check('Read LQA by service '+x.k,True)
        elif rc!=ls.NOT_RUN:c.check('Read LQA by service '+x.k,False,rc)
    cleanup(c,st)

def cleanup(c,st):
    import rlsu_leg
    for x in st.st:
        def off(io):
            ok,words=rlsu_leg.ale_off_verify(io)
            c.check('ALE answers off '+x.k,ok,words)
            setting=io.walk(lambda d:c.aw.ale_answers_walk(io,d))[0]
            c.check('Settings show ALE answers off '+x.k,setting=='off',setting)
            status=x.api(cmd='status')
            c.check('EMCON released '+x.k,status.get('emcon') is False)
        c.view(x,off)

def run(c,st,env):
    a,b=st.st
    if c.label=='collective':
        import ale_leg
        with ExitStack() as stack:
            pages={}; addrs={}
            for x in (a,b):
                io=c.aw.StandIO(x.k,x.s['api'],x.s['web'],os.environ['GALE_CHROME'],c.rundir,env)
                stack.callback(io.close)
                io.ctl_status=lambda x=x:x.ctl({'cmd':'status'})
                pages[x.k]=io
                addrs[x.k]=c.rt.address(x.s)
                c.aw.kiosk_ready(io.cdp,40);c.snap(io.cdp,'ready')
            rc=ale_leg.collective_leg('b','a',pages,addrs,on_kiosk=lambda page,fn:page.walk(fn),out=c.say)
            c.check('Group, AnyCall and AllCall',rc==0,rc)
    elif c.label=='scan':
        for x in st.st:
            def select(io):
                before=set(c.aw.services_now(io).split())
                other=c.rt.SECOND
                for task,want in [('change',before^{other}),('restore',before)]:
                    io.walk(lambda d:c.aw.pick_services(io,d,want))
                    now=c.aw.services_now(io)
                    c.check(x.k+' '+task+' worked services',set(now.split())==want,now)
                    io.walk(c.aw.go_home)
            c.view(x,select)
    elif c.label=='tx':
        import tx_read_leg as tx
        c.view(b)
        def probe(io):
            assert Path(a.ctl_sock).resolve().is_relative_to(Path(st.root).resolve())
            p=sp.run([sys.executable,'-I','-',a.ctl_sock,str(tx.IDLE_S)],input=tx.READ_PY,capture_output=True,text=True,check=True,timeout=90)
            rep=json.loads(p.stdout)
            (c.O/'read.json').write_text(p.stdout)
            rc=tx.run(stations=('a',),report=lambda _:rep,out=c.say)
            c.check('Controller TX read on the stand radio',rc==0,rc)
        c.view(a,probe)
    elif c.label=='cleanup':cleanup(c,st)
    elif c.label=='service':c.aw.run_multi_service_case(c.summary,c.rundir,st,env,c.say)
    else:raise ValueError(c.label)
