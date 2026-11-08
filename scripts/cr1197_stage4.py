"""Serial closeout controls, independent replay, pins and owned bulk manifest."""
import json,random,signal,subprocess,time
from cr1197_common import *
from cr1197_solver import call,configs
from cr1197_cipher import encode,grade

def pychild(script,cap,tag):
    elapsed=clock('stage4_before_'+tag)
    cap=min(cap,int(12600-elapsed-40))
    if cap<1:raise RuntimeError('Hard awake limit prevents helper admission: '+tag)
    receipt=OUT/(tag+'_RESOURCE1197.json')
    subprocess.run([PYTHON,str(ROOT/'scripts/cr1197_limit.py'),'--mode','libproc','--cap',str(cap),
                    '--memory',str(6*1024**3),'--receipt',str(receipt),'--',script],check=True,cwd=ROOT)

def r6_control():
    cfg=configs()[6];rng=random.Random(1197500900)
    key=dict(period=23,rank=5,multiplier=82,power=81,shift=82,offsets=[3]*5+[0]*4,tau=[i%6 for i in range(27)])
    sigma=rng.sample(range(83),83);pt=[]
    for n in [98,102,117,101,136,123,118,119,113]:pt.append(rng.sample(range(27),27)+[rng.randrange(27) for _ in range(n-27)])
    ct=encode(cfg,key,sigma,pt);answer=dict(config=cfg,key=key,sigma=sigma,plaintext=pt,ciphertext=ct)
    ap=BULK/'answers/r6_physical_control.json';ap.write_text(json.dumps(answer,indent=2)+'\n')
    o,m=call(dict(config=cfg,ct=ct,supplied=key,tau=key['tau'],sigma=sigma),30,'r6_physical_control')
    g=grade(o,answer,cfg);assert g['correct']==1027 and g['reencryption'],g
    dump('R6_PHYSICAL_CONTROL1197',dict(utc=utc(),status='PASS',grade=g,tau_values=list(range(6)),
                                     all27letters_in_every_body=True,answer=pin(ap),not_gate_credit=True))

def supervisor_abort_control():
    clock('stage4_supervisor_interrupt_control')
    rp=OUT/'SUPERVISOR_interrupt1197.json';lp=BULK/'logs/supervisor_interrupt.log'
    with lp.open('w') as f:
        child=subprocess.Popen([PYTHON,str(ROOT/'scripts/cr1197_limit.py'),'--mode','libproc','--cap','60',
             '--memory',str(6*1024**3),'--receipt',str(rp),'--',str(BULK/'tmp/dummy.py'),'exit','10'],stdout=f,stderr=subprocess.STDOUT,cwd=ROOT)
        time.sleep(1);child.send_signal(signal.SIGTERM);child.wait(timeout=10)
    receipt=json.loads(rp.read_text());assert receipt['reason']=='INTERRUPTED' and receipt['reaped']

def preservation_and_manifest():
    clock('stage4_preservation_and_manifest')
    pins=json.loads((OUT/'PINS1197.json').read_text())['pins'];checks=[]
    for old in pins:
        new=pin(ROOT/old['path']);checks.append(dict(path=old['path'],unchanged=new==old))
    assert all(c['unchanged'] for c in checks),checks
    # Inputs and evaluator witnesses must refer to the same planted packet,
    # including every capped call where no recovered-key check is possible.
    packets=[]
    r=json.loads((OUT/'R_CALLS1197.json').read_text())
    for row in r['rows']:
        if 'answer' not in row:continue
        a=json.loads((ROOT/row['answer']).read_text());ct=json.loads((ROOT/row['input']).read_text())['ct']
        assert ct==a['ciphertext']==encode(a['config'],a['key'],a['sigma'],a['plaintext'])
        packets.append(dict(tag=row['tag'],cells=sum(map(len,ct)),supplied_plant_reencryption=True))
    dump('PRESERVATION1197',dict(utc=utc(),status='PASS',pins=checks,planted_packets=packets))
    files=[pin(p) for p in sorted(BULK.rglob('*')) if p.is_file() and p.name!='.gitignore' and not any(x in p.parts for x in ['cache','__pycache__'])]
    dump('GENERATED_MANIFEST1197',dict(utc=utc(),files=files,total_bytes=sum(x['bytes'] for x in files),
          regeneration='cr1197_stage0.py; cr1197_sources.py; cr1197_panel.py freeze/pilot/main; cr1197_stage3.py under its declared foreground caps; cr1197_stage4.py. Existing exposure tags intentionally refuse overwrite. Source URL/hash pins must match, otherwise preserve and stop regeneration.',
          excluded='Only task-local ignored cache entries and .gitignore; no other clone or scratch traversal.'))

def main():
    clock('stage4_start');r6_control();supervisor_abort_control()
    calls=json.loads((OUT/'R_CALLS1197.json').read_text())
    qualifying=any(x.get('language')=='FI' and x.get('grade',{}).get('gate_success') for x in calls['rows'])
    if qualifying:
        pychild('scripts/cr1197_assets.py',60,'ASSET_PREP')
        pychild('scripts/cr1197_parent.py',120,'PARENT_PREFLIGHT')
        pychild('scripts/cr1197_prepare_draft.py',60,'DRAFT_PREPARE')
        pychild('scripts/cr1197_test_longjob.py',600,'LONGJOB_TEST')
    pychild('scripts/cr1197_support_audit.py',180,'SUPPORT_AUDIT')
    pychild('scripts/cr1197_replay.py',60,'REPLAY')
    preservation_and_manifest();clock('stage4_controls_complete')
if __name__=='__main__':main()
