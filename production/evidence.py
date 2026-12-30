"""Index recorded checks separately from the media QA results."""
from pathlib import Path
from scenes import ROWS,TAKES,CARDS,fname
from verify import p,load,d
import json,re,os

def clean(s):
    s=re.sub(r'/workspace/[^ ]+','[local file]',s)
    s=re.sub(r'\(pressed [^)]*\)','',s)
    return ' '.join(s.split())[:240]

def recorded(t):
    r=load(p/'takes'/t/'result.json')
    return [dict(name=clean(ph['name']),result=ph['result'],
        checks=[dict(check=clean(z['label']),result=z['result']) for z in ph['steps']]) for ph in r['phases']]

def build():
    menu=load(Path(os.environ['S'])/'tools/harness_targets.json')['systems']['choice6']
    assert ['st:'+row[0] for row in ROWS]==menu
    rows=[]
    for i,(slug,name,desc) in enumerate(ROWS,1):
        spec=load(p/'edits'/fname(i)/'edit.json')
        take=spec['take']
        item=dict(chapter=i,name=name,choice6=slug,result=spec['result'])
        local=[]
        if i==8 and not take:
            original=recorded('windows')
            k=next(j for j,ph in enumerate(original) if 'A calls B' in ph['name'])
            local=recorded('reply')+original[k:]
        elif i==11 and not take:
            local=recorded('radio')+recorded('return')
        elif take:
            local=recorded(take)
            if i in (1,3,4,5,6):
                positions={1:[0,3],3:[1,2],4:[4,5],5:[1,2,4,5],6:[6]}[i]
                local=[local[x] for x in positions]
            if i==21:local=local[:1]
            if i==22:local=local[1:]
        if local:item['station_checks']=local
        source=[a[0] for a in CARDS.get(i,[])]
        if i==3:source.append('fresh_station')
        if source:
            item['offline']=[]
            for suite in source:
                r=load(p/'fixtures'/(suite+'.json'))
                assert r['passed']
                item['offline'].append(dict(script='tests/test_'+suite+'.py',case=r['case'] or 'all',tests=r['count'],passed=True))
        if i==7:
            r=load(p/'takes'/take/'walk/playwright.json')
            assert r['ok']
            item['browser_steps']=[dict(check=z['name'],passed=z['ok']) for z in r['steps']]
        if i==13:
            r=load(p/'takes'/take/'voice-t1.json')
            item['voice']=[dict(direction=z['direction'],ready_ms=z['ready_ms'],passed=z['ok']) for z in r['cases']]
        if i==16:
            item['received_modes']=[a['mode'] for a in map(json.loads,(p/'takes'/take/'a-events.jsonl').read_text().splitlines()) if a.get('event')=='burst']
        if i==17:
            rep=load(p/'takes'/take/'read.json')['reply']
            item['simulated_radio']=dict(f7=rep['f7']['hex'],bd=rep['bd']['hex'],ptt_tx=rep['f7']['ptt_tx'])
        if i==18:
            item['calls']=[a['note'] for a in map(json.loads,(p/'takes'/take/'events').read_text().splitlines()) if re.match(r'^(PASS|FAIL) (group|anycall|allcall)\b',a.get('note',''))]
        rows.append(item)
    path=d/'test-results.json'
    path.write_text(json.dumps(dict(suite='mARScom candidate 9',scope='Local software counterparts of choice 6',chapters=rows),indent=2)+'\n')
    return rows
if __name__=='__main__':build()
