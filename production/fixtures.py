"""Run the upstream offline test cases that cover physical-only steps."""
import subprocess as sp, os, sys, json, re, time
from pathlib import Path
r=Path(os.environ['ROOT'])
tests=r/'release/station/tests'
out=r/'production/fixtures'
out.mkdir(exist_ok=True,parents=True)
for name in sys.argv[1:] or ['scan_services_leg','word_label_leg','tx_read_leg','key_order_leg','gale_key:ControllerOnly','air_steps_leg','step0_keyed','lqa_service_leg','ale_leg','fresh_station:StationRun']:
    suite,_,case=name.partition(':')
    args=[sys.executable,'-IB',f'test_{suite}.py','-v']+([case] if case else [])
    start=time.time()
    p=sp.run(args,cwd=tests,stdout=sp.PIPE,stderr=sp.STDOUT,text=True,timeout=420)
    log=p.stdout
    (out/(suite+'.log')).write_text(log)
    tests_run=re.search(r'Ran (\d+) tests?',log)
    record=dict(suite=suite,case=case,seconds=round(time.time()-start,3),passed=p.returncode==0 and bool(tests_run),count=int(tests_run[1]) if tests_run else 0,steps=re.findall(r'^(test_\w+) .*?\.\.\. ok$',log,re.M),result=log.strip().splitlines()[-1])
    (out/(suite+'.json')).write_text(json.dumps(record,indent=2))
    print(suite,case,record['passed'],record['count'],record['result'],flush=True)
