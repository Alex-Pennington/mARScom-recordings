"""Make the edit decision list, verify the UI walk and extract two unmodified audio intervals."""
from pathlib import Path
import json,sys,math
import numpy as np
from inspect_take import read,data,writewav,HZ
take=Path(sys.argv[1]).resolve()
out=Path(sys.argv[2]).resolve()
out.mkdir(parents=True,exist_ok=True)
walk=json.loads((take/'playwright.json').read_text())
assert walk['ok'] and len(walk['steps'])==20 and all(x['ok'] for x in walk['steps'])
assert json.loads((take/'summary.json').read_text())['passed']==2
events=read(take)
sn=[r for r in events if r['kind']=='snap']
act=[r for r in events if r['kind']=='action']
assert [r['value'] for r in act[:20]]==['F2',walk['b'],'Tab',act[3]['value'],'Tab','ROUND TRIP','Ctrl+Enter','y','F5','F3','Home','Enter','ArrowRight','ArrowRight','ArrowRight','K','y','F5','Home','Enter']
assert [r.get('tab') for r in sn[12:16]]==['TEXT','DECODED','EVENTS','PROPS']
for i,a in enumerate(act[:20]):
    k=next(z for z in sn[i+1:] if z['side']==a['side'])['keys']
    assert ''.join(x['key'] for x in k)==a['value'].replace('Ctrl+','Control'),(i,k)
def frame(k,ms):
    return max((r for r in events if r['kind']=='film' and r['side']==k and r['ms']<=ms),key=lambda x:x['ms'])['f']
xx={k:data(take/(k+'.rtp')) for k in 'AB'}
def burst(k):return xx[k][1]['bursts'][0][0]*1000-530
sends=[burst('B'),burst('A')]
assert act[8]['ms']<sends[0] and act[17]['ms']<sends[1]
cuts=[]
pos=0
def add(seconds,tag,title,side,desc,keys,shot,tx=None):
    global pos
    n=round(30*seconds)
    r=sn[shot] if isinstance(shot,int) else None
    m=r['ms'] if r else shot
    files={k:(r['f'] if r and r['side']==k else frame(k,m)) for k in 'AB'}
    if tx:files={k:frame(k,m+n*1000/60) for k in 'AB'}
    cut=dict(num=len(cuts)+1,frames=n,first=pos,tag=tag,title=title,side=side,desc=desc,keys=[act[i] for i in keys],
           files=files,ms=m,tx=tx)
    cuts.append(cut)
    pos+=n
add(3.2,'START','Message and receipt','AB','Two software stations exchange a message and a receipt over simulated air.',[],0)
add(2.2,'COMPOSE','Open a new message','A','F2 opens the message form with the cursor in the To field.',[0],1)
add(2,'COMPOSE','Address the message','A','Station A enters the call sign for Station B.',[1],2)
add(2.6,'COMPOSE','Enter the subject','A','Tab moves to Subject. The test gives this exchange its own number.',[2,3],4)
add(2.3,'COMPOSE','Add the message text','A','The message body is just two words, ROUND TRIP.',[4,5],6)
add(3.6,'SEND','Check the send prompt','A','The prompt names the recipient and channel. Nothing goes on air until confirmation.',[6],7)
add(2,'SEND','Confirm the send','A','The operator approves message '+walk['id']+'. The help line confirms it is queued.',[7],8)
add(2,'SEND','Follow the outbox','A','F5 opens the outgoing queue. The message is waiting for transmission.',[8],float(sends[0]-150))
add(8.4,'MESSAGE','Message on the link','AB','Station B hears the 110A modem burst on the right audio channel.',[],sends[0],'A')
add(2.4,'RECEIVE','Find the new message','B','F3 opens the inbox. Home selects the first row from Station A.',[9,10],11)
add(2.7,'RECEIVE','Read the received text','B','The subject and message body match the text Station A sent.',[11],12)
add(2,'INSPECT','Check the decoded view','B','The message was sent in the clear, so this tab has no additional text to show.',[12],13)
add(2,'INSPECT','Read the event log','B','The event records a routine message from '+walk['a']+'.',[13],14)
add(3,'INSPECT','Inspect reception details','B','The station reports 600 bps, short interleaving and a passing checksum.',[14],15)
add(3.6,'RECEIPT','Request a station receipt','B','Uppercase K asks the station to acknowledge the message and send a receipt back.',[15],16)
add(2,'RECEIPT','Confirm the receipt','B','Station B queues its receipt for the original sender.',[16],17)
add(2,'RECEIPT','Follow the return queue','B','The receipt has its own outbox entry, QQ9BBB2-1.',[17],float(sends[1]-180))
add(4.3,'RETURN','Receipt on the link','AB','Station A hears the shorter reply on the left audio channel.',[],sends[1],'B')
add(2.4,'VERIFY','Check the original outbox','A','The original message now shows a station receipt from '+walk['b']+'.',[18],19)
# Last film frame of the first direction before the first input of the reverse test.
add(4.2,'VERIFY','Receipt confirmed','A','The Arrived? panel links receipt QQ9BBB2-1 to message '+walk['id']+'.',[19],float(act[20]['ms']-1))
sound=np.zeros((pos*1600,2),dtype='<i2')
for c in cuts:
    if not c['tx']:continue
    offset=c['first']*1600
    length=c['frames']*1600
    rx='B' if c['tx']=='A' else 'A'
    a,b=xx[rx][1]['bursts'][0]
    assert c['ms']/1000 < a < b < (c['ms']/1000+length/HZ-.1)
    for ch,k in enumerate('AB'):
        samples,meta=xx[k]
        start=round((c['ms']/1000-meta['start'])*HZ)
        sound[offset:offset+length,ch]=samples[start:start+length]
writewav(out/'T1-link.wav',sound)
(out/'edit.json').write_text(json.dumps(dict(fps=30,frames=pos,shots=cuts,channels={k:v[1] for k,v in xx.items()}),indent=2))
print('Total',pos/30,'s')
for c in cuts:print('%2d  %4.1f  %-30s %s %s'%(c['num'],c['first']/30,c['title'],*c['files'].values()))
