from study419 import *
from report419 import render
def seal():
    clock('Stage0 before core freeze')
    try:os.nice(10);priority='own process nice+10; children inherit'
    except OSError as e:priority='own process nice request denied: '+str(e)
    save('PRIORITY.json',dict(priority=priority,workers=1,threads=1))
    files=read('INPUT_CLOSURE.json')['files'];verified=[]
    for x in files:assert pin(x['path'])==x;verified.append(x)
    local=['common419.py','canonical419.cjs','physical419.py','worker419.cjs','block_null419.cjs','triangle419.py','detector419.cjs','study419.py','report419.py','setup419.py','INPUT_CLOSURE.json']
    save('CORE_SEAL.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),before_pilot=True,pins=[pin(OUT/p) for p in local]+verified))
    save('PROTOCOL.json',dict(step=419,synthetic_only=True,stage_caps=[1800,2700,2700,4500,900],source='unchanged370/271 A+BE3 factory; source keyed trial419+, inherited internals frozen',canonical='byte-copy381 K0 physical engine;172/cardv5 counters;368/382 floors;380 triangle',targets=TARGETS,floors=FLOORS,pilot=dict(n=8,en=4,fi=4,trials=balanced(419100000,8),baseline_E8_band=[.38,.52],baseline_joint_min=2,injected397_E8_max=.30,advance_E8_max=.35,advance_triangle_floor_min=3),main=dict(n=32,en=16,fi=16,trials=balanced(419200000,32),bootstrap=2000,bootstrap_seed=419300000,median_E8_max=.227,E8_reference_inside_central95=True,median_S2=[55,80],median_triangle_min=25,conflicts=0,joint_min=10,marginal_and_b_reference_inside_central95=True),power_injection='eight affine relabellings of physical three-body397 witness; no natural-source or nine-body floor credit',null='own isomorph blocks/histogram/opening/no-double preserving,2048 proposals, not mixing certified',verdicts=['STRUCTURED_ESCAPE','STRUCTURED_PARTIAL','NONE','FAILED_CONTROL'],recovery='untested;98%+proven equivalence unchanged'))
def fixture_counts(s,total,early):
    s['lag_counts']=[0]*64;s['lag_counts'][0]=early;s['lag_counts'][16]=total-early;s['S2']=total;s['E8']=early/total;s['counts']=[sum(s['lag_counts'][a:b]) for a,b in C.EDGES]
def rehearsal():
    clock('Stage0 before witness and serialized rehearsal')
    save('WITNESS_CONTROL.json',dict(status='PASS',cases=witness()))
    z,ss,qs=stage('rehearsal',419090000,2,[],1200)
    base=dict(pilot=z,verdict=dict(verdict='NONE',reason='Artificial rehearsal only.',next='No scientific credit.'))
    text=render(base);(GEN/'rehearsal_report.md').write_text(text);assert render(json.loads(json.dumps(base)))==text
    faults=[]
    for label in ['missing','duplicate','S2','support','key','null_histogram','null_permutation']:
        a,b=copy.deepcopy(qs),copy.deepcopy(ss)
        if label=='missing':a.pop();b.pop()
        if label=='duplicate':a[-1]=copy.deepcopy(a[0]);b[-1]=copy.deepcopy(b[0])
        if label=='S2':b[0]['S2']+=1
        if label=='support':b[0]['triangle_agreements']+=1
        if label=='key':a[0]['key']['deck'][0],a[0]['key']['deck'][1]=a[0]['key']['deck'][1],a[0]['key']['deck'][0]
        if label=='null_histogram':a[1]['S'][0][0]=(a[1]['S'][0][0]+1)%83
        if label=='null_permutation':a[1]['null_receipt']['P'][0]=a[1]['null_receipt']['P'][1]
        try:validate(a,b,[],balanced(419090000,2))
        except (AssertionError,ValueError,IndexError,KeyError):faults.append(label)
        else:raise AssertionError('accepted corruption '+label)
    fake=[]
    for i in range(32):
        for a in ['K0','AP10']:
            for null in [False,True]:
                s=copy.deepcopy(ss[0]);s.update(id=a+('_NULL' if null else ''),trial=419080000+i,control=null,language='en' if i<16 else 'fi',doubles=0,triangle_failures=0,closure_status='AT_LEAST')
                for k,v in FLOORS.items():s[k]=v
                s['hits']={k:True for k in FLOORS};s['joint']=True;s['b']=TARGETS['b']
                for k in MARGINALS:s[k]=TARGETS[k]
                fixture_counts(s,66,12 if i<16 else 16);fake.append(s)
    branches={}
    for label in ['STRUCTURED_ESCAPE','PARTIAL_S2','PARTIAL_MARGINAL','NONE']:
        f=copy.deepcopy(fake)
        for s in f:
            if s['id']=='AP10':
                if label=='PARTIAL_S2':fixture_counts(s,40,8 if s['trial']<419080016 else 10)
                if label=='PARTIAL_MARGINAL':s['F_early']=.3
                if label=='NONE':fixture_counts(s,66,30);s['passages']=0;s['hits']['passages']=False;s['joint']=False
        path=GEN/(label+'_fixture.jsonl');stream(path,f);zz=finalizer(rows(path),['AP10'],True)
        expected='STRUCTURED_PARTIAL' if label.startswith('PARTIAL') else label;assert zz['verdict']==expected,(label,zz['gates'])
        bb=dict(base,main=zz,verdict=dict(verdict=expected,reason='Artificial branch fixture.',next='No scientific credit.'));doc=render(bb);assert expected in doc and table(zz,'## Main') in doc
        (GEN/(label+'_report.md')).write_text(doc);branches[label]=expected
    for label in ['FAILED_CONTROL']:
        bb=dict(base,verdict=dict(verdict=label,reason='Artificial stop fixture.',next='No scientific credit.'));assert label in render(bb);branches[label]=label
    save('REHEARSAL.json',dict(status='PASS',artificial_groups=2,serialized_export_validator_finalizer_report=True,verdict_branches=branches,rejected_faults=faults,before_pilot=True))
    assert clock('Stage0 complete')<=1800
if __name__=='__main__':seal();rehearsal()
