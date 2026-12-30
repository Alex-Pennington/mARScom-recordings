"""Generate an edit and a stereo PCM master for each part, retaining sample-clock time in every burst."""
import sys,os,math,json,re,itertools,collections,wave
from pathlib import Path
import numpy as np
from scenes import ROWS,CARDS,TAKES,fname
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'pilot'))
from inspect_take import data,writewav,HZ
ROOT=Path(os.getenv('ROOT',here.parent))
P=ROOT/'production'
def get(p):return json.loads(p.read_text())
def side(e):return 'A' if '101/' in e.get('url','') else 'B'
def fix(s):
    return {'ArrowRight':'→','ArrowLeft':'←','ArrowUp':'↑','ArrowDown':'↓','Escape':'Esc',' ':'Space','Backspace':'Bksp'}.get(s,s.replace('text:',''))
def compress(keys):
    out=[]
    for raw,grp in itertools.groupby(keys):
        n=len(list(grp))
        k=fix(raw)
        if n>1:k+=' ×'+str(n)
        out.append(k)
    return out
def title_for(keys,scr,question):
    k=keys[-1]
    if k=='y':return 'Confirm the request','The station accepts the confirmation key. Watch the status line for its response.'
    if k=='F8' and 'F10' in keys:return 'Return to Operate','F10 brings up the start screen. F8 switches the station back to Operate.'
    if k=='F11':return 'Toggle emission control','F11 changes emission control. The test reads the station’s grants after the change.'
    if k=='s' and scr=='BBS-SETUP':return 'Review automatic operation','The highlighted row controls how the station handles incoming messages.'
    if k=='K':return 'Request a receipt','The station asks for confirmation before returning a receipt to the sender.'
    if k=='Ctrl+Enter':return 'Review the prompt','Read the confirmation panel before the next key. The station waits for approval.'
    if question:return 'Check the prompt','The confirmation panel stays on screen so you can read the request before the next key.'
    if k.startswith('text:'):return 'Enter the response','The test enters the requested text in the station’s active field.'
    if k=='F2':return 'Open Compose','The station opens a new message for the other end of the link.'
    if k=='F5':return 'Follow the outbox','The outgoing queue shows the current delivery state.'
    if k=='F3' or 'F3' in keys:return 'Check the inbox','The receiving station opens its incoming messages.'
    if k=='ArrowRight' and scr=='MSG-VIEW':return 'Inspect the message','Move through the received message tabs and inspect the details.'
    if k=='Enter' and scr=='MSG-VIEW':return 'Read the message','Check the selected message and its delivery details.'
    if k=='r' and scr=='BOOK':return 'End the link','The caller asks to release the current link from the station book.'
    if k=='l' and scr=='BOOK':return 'Set up the call','The station book offers the available calling options for this address.'
    if k=='F10':return 'Back to Start','F10 returns to the start screen in the current layer.'
    if k=='F8':return 'Switch layers','F8 switches between station setup and operation.'
    if k in ('Escape','Esc'):return 'Close the panel','Escape leaves the current panel without confirming a new action.'
    if k.startswith('Arrow') or k=='Home':return 'Select the row','The highlight follows the selection in the active list.'
    if scr=='SETTINGS' and k=='Space':return 'Change the selection','Space toggles the highlighted service. The change still needs confirmation.'
    if k=='Tab':return 'Move to the next field','Tab moves the cursor through the active form.'
    return {'SETTINGS':('Station settings','Check the current configuration and the options available to the operator.'),
    'STEPS':('Station steps','The screen lists the available steps and their current state.'),
    'BOOK':('Station book','Check the selected station and the link state in the book.'),
    'MAIN':('Station status','The start screen shows the operating layer and the current station state.'),
    'MSG-COMPOSE':('Prepare the message','Check the active message fields and the selected transmission options.'),
    'MSG-OUTBOX':('Check delivery','Read the outgoing queue to see how far the message has progressed.'),
    'MSG-VIEW':('Inspect the record','Read the selected message and its status on the station screen.'),
    'MSG-INBOX':('Read the inbox','The inbox lists incoming messages and receipts.'),
    'BBS-SETUP':('Automatic operation','Review the settings for the station’s automatic responses.')}.get(scr,('Station controls','Follow the key sequence in the active panel and check the resulting station state.'))

def make(i,part=None):
    if i==8 and not part and get(P/'takes'/TAKES[i]/'result.json')['result']!='pass':
        return combine(8,('reply','windows'))
    if i==11 and not part and get(P/'takes'/TAKES[i]/'result.json')['result']!='pass':
        retry=P/'takes/return/result.json'
        if retry.exists() and get(retry)['result']=='pass':
            return combine(11,('radio','return'))

    slug,title,desc=ROWS[i-1]
    target=P/'edits'/(fname(i) if not part else 'direction-'+part);target.mkdir(parents=True,exist_ok=True)
    t=part or TAKES.get(i)
    if i==22 and not (P/'takes'/t/'result.json').exists():t=TAKES[21]
    take=P/'takes'/t if t else None
    shots=[];sounds={};meta={};calls={}
    def add(kind,duration,**kw):
        shots.append(dict(kind=kind,frames=int(math.ceil(duration*6))*5,**kw))
    def card(tag,heading,rows,ref,duration=9):
        add('card',duration,tag=tag,title=heading,rows=rows,ref=ref)
    def cards():
        for suite,heading,items in CARDS.get(i,[]):
            tests=get(P/'fixtures'/(suite+'.json'))
            assert tests['passed'] and tests['count']
            name='test_'+suite+'.py'
            if tests['case']:name+='  /  '+tests['case']
            card('OFFLINE FIXTURE',heading,items,f"{name}    ·    {tests['count']} tests passed",10)
    if t:
        report=get(take/'result.json')
        status=report['result']
        if i==11 and status=='fail':
            fails=[step for ph in report['phases'] for step in ph['steps'] if step['result']=='fail']
            assert len(fails)==1 and 'RLSU channel or response window elapsed' in str(fails[0]['evidence'])
            assert report['phases'][0]['result']=='pass' and get(take/'arq-rlsu-b/leg-arq.json')['ok']
            assert len([ph for ph in report['phases'] if 'ALE answers off' in ph['name'] and ph['result']=='pass'])==2
            status='B called A successfully, A’s call to B timed out'
        elif i==21 and status=='fail':
            steps=report['phases'][0]['steps']
            failed=[s for s in steps if s['result']=='fail']
            assert not report.get('error') and len(failed)==1 and 'nothing to end' in str(failed[0]['evidence'])
            assert any(s['result']=='pass' and 'linked on QAF1' in str(s['evidence']) for s in steps)
            assert any(s['result']=='pass' and 'ranks QAF1 above QAF2' in s['label'] for s in steps)
            status='polls and channel selection passed, manual link release failed'
        elif i==18 and status=='fail':
            text=(take/'events').read_text()
            assert not report.get('error') and 'FAIL group:' in text and 'no slotted response' in text
            assert 'PASS anycall Appendix A' in text and 'PASS allcall Appendix A' in text
            status='group call missed its response slot, AnyCall and AllCall passed'
        elif i!=22 and not part and status!='pass':
            raise ValueError(f'{t} needs review before editing')

        calls={s['key'].upper():s['call'] for s in get(take/'stations.json')}
        events=sorted(map(json.loads,(take/'events').read_text().splitlines()),key=lambda e:e['ms'])
        since=0
        if part=='windows':
            # The reverse run was filmed after the first direction timed out.
            # Use only the subsequent independently graded, complete A-calls-B case.
            since=next(e['ms'] for e in events if 'controller stand ARQ case: FAIL' in e.get('note',''))
            phases=report['phases']
            index=next(j for j,x in enumerate(phases) if 'A calls B' in x['name'])
            assert all(x['result']=='pass' for x in phases[index:])
            status='pass'
            events=[e for e in events if e['ms']>since]
        frames=[e for e in events if 'f'in e]
        # Ignore Chrome's first navigation paint. StandIO only records after the kiosk is ready.
        usable=[e for e in frames if e['source']=='cdp' or int(e['f'].split('-')[-1].split('.')[0])>=3]
        def files(when,focus=None):
            out={}
            for k in 'AB':
                candidates=[f for f in usable if side(f)==k]
                if not candidates:continue
                before=[f for f in candidates if f['ms']<=when]
                if not before:
                    # A ready view of the peer before its first action.
                    limit=next((e['ms'] for e in events if 'key'in e and side(e)==k),10**16)
                    before=[f for f in candidates if f['ms']<=limit] or candidates[:1]
                out[k]=before[-1]['f']
            if focus:out[side(focus)]=focus['f']
            return out
        def intro():
            fs=files(next((e['ms']-1 for e in events if 'key'in e),10**16))
            if fs:add('intro',4.8,title=title,desc=desc,files=fs)
        def view(k,title,desc,tag,duration=5):
            add('screen',duration,side=k,files=files(10**16),title=title,desc=desc,tag=tag,keys=[])
    else:status='fixture'
    if i==1:
        intro()
        card('LOCAL STATIONS','Core and service checks',[
         ('Station A','The line API answered for '+calls['A']+'. Its core accepted the test service tables.'),
         ('Station B','The line API answered for '+calls['B']+'. Its core accepted the same three services.'),
         ('Test setting','The temporary tables belong to the user running the software stand.')],'appliance-core    /    --check-services    ·    Both stations passed')
    elif i==3 or i==4:
        k='A' if i==3 else 'B'
        view(k,title,desc,'LOCAL STARTUP',6)
        if i==3:
            assert get(P/'fixtures/fresh_station.json')['passed']
            card('OFFLINE FIXTURE','Fresh station setup',[
             ('Channel plan','Load the fixture’s channel rows into the temporary station.'),
             ('Station update','Apply the test checkout and verify its records.'),
             ('Dummy load','Check the simulated operator confirmation during setup.')],'test_fresh_station.py    /    StationRun    ·    23 tests passed')
    elif i==5:
        intro()
        counts={p['name'][0]:p['steps'][0]['evidence'][0] for p in report['phases'] if 'incoming RTP' in p['name']}
        card('LOCAL STATIONS','Receive path ready',[
         ('Station A',calls['A']+' matched its service address. The live modem reported '+counts['a']+' packets.'),
         ('Station B',calls['B']+' matched its service address. The live modem reported '+counts['b']+' packets.'),
         ('Pair ready','Each core answered the address check before the two-way message test.')],'agent_walk.py    /    address_step    ·    rt_stand.py    /    live_status')
    elif i==6:
        view('A',title,desc,'SIMULATED FT-897D',4)
        f=report['phases'][-1]
        assert len(f['steps'])==8 and f['result']=='pass'
        card('CONTROLLER CHECK','Set the front end',[
         ('First read','The controller set the front end at startup and preserved the adjacent bytes.'),
         ('Repeat read','A second check found the correct setting and skipped the write.'),
         ('Panel change','The controller corrected a new setting and read the value back.')],'agent_walk.py    /    run_frontend_case    ·    Checks 1–4')
        card('CONTROLLER CHECK','Check fault handling',[
         ('Write refused','The simulated radio ignored the write. The check returned exit code 1.'),
         ('Read refused','The read timed out. The check returned exit code 2 and wrote nothing.'),
         ('Recovery','Each time the radio responded again, the controller restored the setting.')],'agent_walk.py    /    run_frontend_case    ·    Checks 5–8')
    elif t:
        if i!=22:
            intro()
            if part=='return':shots[0]['desc']='Retry on a fresh pair. Station A calls B, then sends a message and waits for its receipt.'
            if i==8 and part:shots[0]['desc']='Station '+('B calls station A.' if part=='reply' else 'A calls station B.')+' The test checks a lost link, a local transmission and recovery from a dropped data frame.'
        if i==22:
            cards()
            assert all(p['result']=='pass' for p in report['phases'] if p['name'].startswith(('ALE answers off','Settings show ALE','EMCON released')))
            status='fixture and cleanup'
        if i==17:
            view('A',title,'The controller reported F7 at 80 and BD at FF. The simulated radio supplies the recorded BD receive byte.','CONTROLLER READ')
        if i not in (17,22):
            for k in 'AB':
                sounds[k],meta[k]=data(take/(k+'.rtp'))
            audio=sorted((a,b,k) for k in 'AB' for a,b in meta[k]['bursts'] if a*1000>since)
        else:audio=[]
        windows=[]
        for a,b,k in audio:
            if windows and a-windows[-1][1]<.86 and k==windows[-1][2]:
                windows[-1][1]=b
            else:windows.append([a,b,k])
        moves=[]
        for j,(a,b,k) in enumerate(windows):
            left=min(.34,(a-windows[j-1][1])/2) if j else .34
            right=min(.42,(windows[j+1][0]-b)/2) if j+1<len(windows) else .42
            start=a-max(0,left)
            moves.append((start*1000,'audio',dict(rx=k,ms=start*1000,duration=b+max(0,right)-start)))
        boundary=next((e['ms'] for e in events if e.get('note','').startswith('LQA database read')),10**16)
        keys=[e for e in events if 'key'in e and ((e['ms']>=boundary)==(i==22))]
        # Combine an uninterrupted typed run. Keep prompts separate from their confirmations.
        grouped=[]
        for e in keys:
            key=e['key']
            if grouped:
                last=grouped[-1][-1];seq=[x['key']for x in grouped[-1]]
                prev=last['key']
                gap=e['ms']-last['ms']
                typing=len(key)==1 and gap<360 and len(prev)==1 and e['source']=='pw' and key not in ('K','y') and e.get('screen')=='MSG-COMPOSE'
                if i in (8,11,12) and len(key)==len(prev)==1 and gap<1100 and e['source']=='pw' and last.get('screen')==e.get('screen')=='MSG-COMPOSE':
                    typing=True
                arrow=key.startswith('Arrow') or key=='Home'
                stack=(key==prev and arrow) or (key in ('F10','F8') and prev in ('F8','F10')) or (key in ('x','b','p','s') and prev in ('F10','x')) or (key in ('l','ArrowDown','ArrowUp') and prev=='Home') or (prev=='F3' and key=='Home') or (key=='Enter' and prev.startswith('text:'))
                if i in (8,11,12,9,10,21):
                    if key=='Home' and prev=='F5':stack=True
                    if key=='Enter' and prev in ('Home','F3','F5'):stack=True
                    if key.startswith('Arrow') and prev=='Enter' and e['source']=='pw':stack=True
                    if key=='ArrowDown' and prev=='Home':stack=True
                    if key=='F5' and prev=='F5':stack=True
                if key==prev and key=='F8':stack=False
                if key==prev=='Tab':stack=True
                if key=='Enter' and prev in ('Home','ArrowDown','ArrowUp') and e['source']=='cdp':stack=True
                if key=='b' and prev=='F10' and e['source']=='cdp':stack=True
                if key in ('p','s','b') and len(seq)>=4:stack=False
                if key=='F10' and prev=='F8' and len(seq)>1:stack=False
                if e['id']==last['id'] and gap<3200 and (typing or (stack and len(seq)<(10 if key=="Tab" else 6))):
                    grouped[-1].append(e);continue
            grouped.append([e])
        byid=collections.defaultdict(list)
        for f in usable:byid[f['id']].append(f)
        for j,g in enumerate(grouped):
            first,last=g[0],g[-1];k=side(first);end=last['ms']
            seq=[x['key'] for x in g]; klist=compress(seq)
            typing=len(g)>=2 and all(len(x)==1 for x in seq)
            if typing:klist=[''.join(seq)]
            nxt=next((row[0] for row in grouped[j+1:] if row[0]['id']==first['id']),{})
            limit=nxt.get('ms',end+4600)
            same=byid[first['id']]
            if not same:
                print('Missing page',first['id']);continue
            after=[e for e in same if end<e['ms']<=min(limit,end+2300)]
            q=next((e for e in reversed(after) if e.get('q') and seq[-1]!='y'),None)
            fallback=[e for e in same if e['ms']>end]
            focus=q or (after[-1] if after else (fallback[0] if fallback else same[-1]))
            scr=focus.get('screen') or nxt.get('screen') or last.get('screen') or 'KIOSK'
            if scr=='KIOSK' and seq[-1]=='F5':scr='MSG-OUTBOX'
            heading,note=title_for(seq,scr,q)
            if typing:
                heading='Enter the address' if klist[0] in calls.values() else 'Fill the message'
                note='The operator enters the other station’s call sign.' if klist[0] in calls.values() else 'The typed text is held on screen so it can be checked at the receiving station.'
            if seq[-1].startswith('insert:'):
                klist=['Insert text'];heading='Insert the test payload'
                note='The full '+str(len(seq[-1])-7)+'-character message goes into the active field in one operation.'
            if seq[-1].startswith('Click'):
                klist=['Click'];heading='Open the receive log' if i==16 else 'Select the control'
                note='The test opens the receiver log to check the decoded transmission.' if i==16 else 'The test selects this control with the pointer.'
            if i==13 and 'compose-send-voice-clip' in seq[-1]:
                heading='Check the voice option';note='The station checks the voice clip action in Compose.'
            if i==13 and seq[-1]=='Tab' and len(seq)>1:
                heading='Move to the voice control';note='Tab moves the focus to the control for sending a voice clip.'
            if i==13 and 'view-voice-play' in seq[-1]:
                heading='Check voice playback';note='The receiver opens the decoded clip for playback.'
            if i==22:
                heading='Read back ALE answers' if scr=='SETTINGS' else 'Restore the kiosk'
                note='Settings shows that the station’s ALE answers are off.' if scr=='SETTINGS' else 'The kiosk returns to the start screen after the readback.'
            if seq[-1]=='y' and i==7:
                heading='Confirm the send';note='The sender confirms the queued transmission. F5 opens the outgoing queue next.'
            if i==7 and seq==['Enter'] and last.get('screen')=='MSG-OUTBOX':
                heading='Receipt confirmed';note='The Arrived? panel connects the returned receipt to the original message.'
            if seq==['F2'] and i==16:heading='Select a payload mode';note='The test opens Compose and fills the form for the next configured mode.'
            if seq==['ArrowRight']*3:
                heading='Inspect reception details';note='Step through the decoded text, events and message properties.'
            seconds=3.2 if q or seq[-1]=='Ctrl+Enter' or typing or heading=='Receipt confirmed' else 2.15
            if i!=7 and len(grouped)>30 and seconds<3:seconds=1.8
            if klist==['F10','F8'] or klist==['F10']:seconds=1.6
            if seq[-1]=='F11':seconds=3.8
            moves.append((first['ms'],'screen',dict(title=heading,desc=note,keys=klist,tag=scr,side=k,ms=focus['ms'],files=files(focus['ms'],focus),duration=seconds)))
        if i in (8,11,12):
            # Preserve every input. Pair field navigation with typing, and collapse
            # repeated visits to the same message during the link checks.
            compact=[]
            for when,kind,opt in sorted(moves,key=lambda v:v[0]):
                if kind=='screen' and compact and compact[-1][1]=='screen':
                    prior=compact[-1][2]
                    if prior['side']==opt['side'] and prior['keys']==['Tab'] and len(opt['keys'])==1 and opt['title'] in ('Enter the address','Fill the message','Insert the test payload'):
                        opt['keys'].insert(0,'Tab')
                        compact.pop()
                    elif prior['side']==opt['side'] and prior['keys']==['F2'] and opt['title']=='Enter the address':
                        opt['keys'].insert(0,'F2')
                        compact.pop()
                    elif prior['side']==opt['side'] and prior['keys']==opt['keys'] and prior['tag']==opt['tag'] and opt['keys'] in (['F5'],['F3']):
                        opt['keys']*=2
                        compact.pop()
                compact.append((when,kind,opt))
            moves=compact
        for _,kind,opts in sorted(moves,key=lambda v:v[0]):
            sec=opts.pop('duration')
            if kind=='screen':
                add(kind,sec,**opts);continue
            k=opts['rx']; start=opts['ms']; nextfiles=[]
            for tick in range(math.ceil(sec*6)):
                pair=files(start+tick*1000/6)
                if not nextfiles or nextfiles[-1][1]!=pair:nextfiles.append((tick,pair))
            add('audio',sec,early=bool(usable and start<usable[0]['ms']),title='Local receive loop' if i==16 else title,files=nextfiles[len(nextfiles)//2][1],film=nextfiles,**opts)
        if i in (7,8,9,10,11,12,13,14,16,18,21) and frames:
            fs=files(boundary-1)
            add('intro',4,title=title,desc=ENDING[i],files=fs,closing=True)
    if part=='reply' and report['result']=='fail':
        failed=[s for phase in report['phases'] for s in phase['steps'] if s['result']=='fail']
        assert failed and all('live 5066 reply window' in s['label'] and 'unexpected data ACK timeout' in str(s['evidence']) for s in failed)
        assert get(take/'arq-windows-b/leg-arq.json')['ok']
        card('LIVE REPLY WINDOWS','Station B calls A',[
          ('Message','Station A received the message after the test dropped the third data frame.'),
          ('Receipt','The return receipt reached station B and showed delivered.'),
          ('Reply timing','The controller logged unexpected data ACK timeouts in both directions.')],'agent_walk.py    /    run_arq_case    ·    B calls A    /    Timing check failed',11)
        shots[-1]['results']=['PASS','PASS','TIMEOUT']
    if i==11 and status!='pass':
        card('ROBUST LINK SETUP','First pair of 3G calls',[
          ('B calls A','Both controllers linked in time. The message and its receipt reached their destinations.'),
          ('A calls B','The response window expired before the station could send its message.'),
          ('Station settings','The test read back automatic ALE answers off on both stations.')],'agent_walk.py    /    run_arq_case    ·    RLSU and ARQ',11)
        shots[-1]['results']=['PASS','TIMEOUT','PASS']
    elif i==11 and part=='return':
        assert get(take/'arq-rlsu-a/leg-arq.json')['ok']
        card('ROBUST LINK SETUP','Station A retries',[
          ('A calls B','The new pair established the 3G link within the reply window.'),
          ('Message and receipt','The message reached station B. Its receipt arrived at station A.'),
          ('Release','Both controllers cleared the link and the test confirmed ALE answers were off.')],'agent_walk.py    /    run_arq_case    ·    A calls B    /    Retry',10)
    elif i==11 and status=='pass':
        labels=[s['label'] for ph in report['phases'] for s in ph['steps'] if s['result']=='pass']
        for phrase in ('establish the link using RLSU within','message and receipt both reach delivered',"both controllers' links clear"):
            assert sum(phrase in s for s in labels)==2
        card('ROBUST LINK SETUP','Two 3G links',[
          ('Response window','The controllers established both links within the required reply window.'),
          ('Message and receipt','Both kiosks showed delivery of the outgoing message and its return receipt.'),
          ('Release','The controllers cleared both links. Automatic ALE answers were off at the end.')],'agent_walk.py    /    run_arq_case    ·    RLSU and ARQ',10)
    if i==12 and status=='pass':
        labels=[s['label'] for ph in report['phases'] for s in ph['steps'] if s['result']=='pass']
        for phrase in ('both links move to QAF1','every burst on QAF1','neither holds a link or a claim'):
            assert sum(phrase in s for s in labels)==2
        card('FOLLOW-ON CHANNELS','From QAF2 to QAF1',[
          ('Call setup','Both stations started on QAF2 and moved to QAF1 in each direction.'),
          ('Traffic','Every message and receipt burst used QAF1, whichever station called.'),
          ('Release','Neither station kept a link or claim after the caller released it.')],'agent_walk.py    /    AQC stand    ·    Both directions',10)
    if i==9 and status=='pass':
        labels=[s['label'] for ph in report['phases'] for s in ph['steps'] if s['result']=='pass']
        for phrase in ('the QSL went out as','machine mode and auto-QSL grants off, read back'):
            assert sum(phrase in s for s in labels)==2
        card('AUTOMATIC RECEIPTS','Two automatic replies',[
          ('A sends to B','Station B keyed its receipt under its automatic acknowledgment grant.'),
          ('B sends to A','Station A returned its own automatic receipt.'),
          ('Final settings','Both stations confirmed that machine mode and automatic receipt grants were off.')],'agent_walk.py    /    run_standing_step_case',10)
    if i==18 and status!='pass':
        card('COLLECTIVE CALLS','Three calls from station B',[
          ('Group call','The caller reported no response in the assigned time slot.'),
          ('AnyCall','With these six-character addresses, station A correctly stayed silent.'),
          ('AllCall','Station A received the call without keying a response.')],'ale_leg.py    /    collective_leg    ·    Appendix A',10)
        shots[-1]['results']=['FAIL','PASS','PASS']
    if i==21 and status!='pass':
        card('LINK QUALITY','Station B selects QAF1',[
          ('Two-way polls','Station B ranked QAF1 ahead of QAF2, even though it measured QAF2 more recently.'),
          ('Channel choice','Station B started on QAF2. Its call to station A linked on QAF1.'),
          ('Manual release','When the test tried to end the call, the station book reported no active link.')],'agent_walk.py    /    run_lqa_case    ·    Station A returned to QAF2',12)
        shots[-1]['results']=['PASS','PASS','FAIL']
    if i!=22:cards()
    if i==22:card('STATION READBACK','End of the sequence',[
       ('ALE answers','Settings on both stations showed automatic ALE answers off.'),
       ('Emission control','The two cores reported emission control released.'),
       ('Teardown','The software stand closed both local stations and stopped their processes.')],'mARScom     /     End of the software sequence')
    pos=0
    for n,s in enumerate(shots):
        s.update(num=n+1,first=pos)
        pos+=s['frames']
    assert pos>0
    mixed=np.zeros((pos*1600,2),dtype='<i2')
    for s in shots:
        if s['kind']!='audio':continue
        for ch,k in enumerate('AB'):
            offset=round((s['ms']/1000-meta[k]['start'])*HZ)
            a=s['first']*1600;b=a+s['frames']*1600
            audio=sounds[k]
            start=max(0,-offset);stop=min(b-a,len(audio)-offset)
            if stop>start:mixed[a+start:a+stop,ch]=audio[offset+start:offset+stop]
    if i==16:
        received=[json.loads(line)['mode'] for line in (take/'a-events.jsonl').read_text().splitlines() if json.loads(line).get('event')=='burst']
        intervals=[s for s in shots if s['kind']=='audio']
        assert len(received)==len(intervals)
        for s,mode in zip(intervals,received):s['title']=mode+'  /  Local receive loop'
    if i==13:
        from voice_edit import add_voice
        add_voice(shots,mixed,take,calls,events)
        desc=shots[0]['desc']
    writewav(target/'link.wav',mixed)
    payload=dict(index=i,slug=slug,title=title,desc=desc,take=t,calls=calls,frames=pos,fps=30,shots=shots,channels=meta,result=status)
    (target/'edit.json').write_text(json.dumps(payload,indent=2))
    print(fname(i),status,len(shots),'shots',round(pos/30,1),'s',len([s for s in shots if s['kind']=='audio']),'audio clips')
ENDING={7:'The original senders can now match both messages to their returned station receipts.',
8:'Check the delivery state of the messages and receipts after the simulated frame loss.',
9:'The test reads back the automatic receipt settings after restoring the station.',
10:'The station reports its emission control state after the final change.',
11:'The test reads back the ALE answer settings after the robust link exchanges.',
12:'Check the station book after traffic returns from the follow-on channel.',
13:'The test compares the received audio with a direct Codec2 decode at each end.',
14:'Both stations once again work the three services they had at the start.',
16:'The receiver log records the result for each numeric payload mode in the test table.',
18:'The controller records the responses to the group call, AnyCall and AllCall.',
21:'The test compares channel rankings with the channel selected for the next call.'}
def combine(i,parts):
    target=P/'edits'/fname(i)
    target.mkdir(exist_ok=True,parents=True)
    combined=None
    with wave.open(str(target/'link.wav'),'wb') as out:
        out.setparams((2,2,HZ,0,'NONE',''))
        for part in parts:
            make(i,part)
            source=P/'edits'/('direction-'+part)
            info=get(source/'edit.json')
            assert info['result']=='pass' or (part in ('reply','radio') and 'TIMEOUT' in info['shots'][-1].get('results',[]))
            if combined is None:combined=dict(info,take=None,frames=0,shots=[],channels={k:{'bursts':[]} for k in 'AB'})
            if info['result']!='pass':combined['result']='delivery passed, B calls A timing failed' if i==8 else 'A’s first call timed out. Both directions delivered messages and receipts after a retry'
            for k in 'AB':combined['channels'][k]['bursts'].extend(info['channels'][k]['bursts'])
            for shot in info['shots']:
                shot['num']=len(combined['shots'])+1
                shot['first']+=combined['frames']
                def paths(fs):return {k:part+'/'+v for k,v in fs.items()}
                if 'files' in shot:shot['files']=paths(shot['files'])
                if 'film' in shot:shot['film']=[[tick,paths(fs)] for tick,fs in shot['film']]
                combined['shots'].append(shot)
            combined['frames']+=info['frames']
            with wave.open(str(source/'link.wav')) as w:out.writeframes(w.readframes(w.getnframes()))
    (target/'edit.json').write_text(json.dumps(combined,indent=2))
    print('Both directions',combined['frames']/30,'s')

if __name__=='__main__':
    for ix in sys.argv[1:]:make(int(ix))
