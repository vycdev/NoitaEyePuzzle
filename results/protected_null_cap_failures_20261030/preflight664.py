#!/usr/bin/env python3
"""Exercise actual report route, exposed packet checks, and serialized sensitivity."""
import copy, hashlib, json, pathlib, sys
P=pathlib.Path(__file__).resolve().parent;R=P.parent.parent
sys.path.insert(0,str(R/'results/dice24_corner_forward_replication_v2_20261030'))
from report646 import measure as old_measure
from runner664 import fixture,summary,save,clock
from check664 import measure,physical,null_check
from bounds664 import reduce_pairs
clock('before_preflight')
G=P/'generated'; sandbox=G/'fixture';sandbox.mkdir(exist_ok=True)
def row(t,arm,o,n,book=1):
    fail=n is None; at=[1,100000] if fail else [1]*9
    return {'trial':t,'arm':arm,'language':'en' if t%2 else 'fi','book':book,'status':'FAIL' if fail else 'OK','original_C5':bool(o),'null_C5':None if fail else bool(n),'attempts':at,'accepted':10,'seconds':.01,'bodies':[{'body':i,'attempts':x,'free':3,'protected':8} for i,x in enumerate(at)],'trajectory':'fixture','calls':1}
rows=[row(t,arm,t%2,(t//2)%2) for t in range(1,5) for arm in ('DICE24','K0')]
assert fixture(rows,sandbox/'success')=='PASS'
fail=copy.deepcopy(rows);fail[0]=row(1,'DICE24',1,None);assert fixture(fail,sandbox/'null_fail')=='PASS';x=json.loads((sandbox/'null_fail/REPORT.json').read_text());assert x['groups']['DICE24/all']['failed']==1 and x['contrasts']['DICE24/all']['missing']==1 and x['contrasts']['DICE24/all']['verdict']=='INCOMPLETE_NULL'
mutants={}
mutants['empty']=[];mutants['missing']=rows[:-1];mutants['duplicate']=rows+[rows[0]]
for name in ('cap_off_by_one','failure_as_success','role','missing_original','body_denominator'):
    q=copy.deepcopy(fail)
    if name=='cap_off_by_one':q[0]['attempts'][-1]=99999;q[0]['bodies'][-1]['attempts']=99999
    if name=='failure_as_success':q[0]['null_C5']=False
    if name=='role':q[0]['arm']='K0'
    if name=='missing_original':q[0]['original_C5']=None
    if name=='body_denominator':q[0]['bodies'].append({'body':2,'attempts':1,'free':1,'protected':1})
    mutants[name]=q
for name,q in mutants.items():assert fixture(q,sandbox/name)=='FAILED_CONTROL',name
assert fixture(rows,sandbox/'budget',budget=False)=='BUDGET_STOP'
assert fixture(rows,sandbox/'control',control=False)=='FAILED_CONTROL'
# Serialize all 256 block populations and drive the same report writer and ledger validation.
pop=json.loads((P/'SENSITIVITY_POPULATION.json').read_text());planted=[]
for block in pop:
    for arm in ('DICE24','K0'):
        v=block[arm];r=row(block['block']+1,arm,v['original'],v['null'],block['book']);planted.append(r)
assert fixture(planted,sandbox/'sensitivity')=='PASS'
r=json.loads((sandbox/'sensitivity/REPORT.json').read_text());assert r['groups']['DICE24/all']['failed']==16 and r['groups']['K0/all']['failed']==6 and r['paired_failure']['all']['difference']==10/256
assert r['groups']['DICE24/book:0']['failed']==12 and r['groups']['K0/book:0']['failed']==4
for arm in ('DICE24','K0'):
    for o in (False,True):
        assert any(v['arm']==arm and v['status']=='FAIL' and v['original_C5']==o for v in planted)
        for n in (False,True):assert any(v['arm']==arm and v['status']=='OK' and v['original_C5']==o and v['null_C5']==n for v in planted)
# Exposed successful original and saved null, independent graph/lag/physical checks.
packets={}
with (R/'results/dice24_corner_forward_replication_v2_20261030/generated/main.jsonl').open() as f:
    for line in f:
        q=json.loads(line)
        if q['trial'] in (646100001,646100002,646100047):packets[q['trial'],q['id']]=q
checks=0
for t in (646100001,646100002,646100047):
    for arm in ('DICE24','K0'):
        q=packets[t,arm];physical(q);own=measure(q);old=old_measure(q)
        for field in ('passages','extras','closures','closure_status','noncommuting','triangle_agreements','triangle_failures','max_offsets','raw_hits','raw_opportunities','counts','opportunities','S2','occupancy','J5','C5'):assert own[field]==old[field],(t,arm,field)
        checks+=1
    q=packets[t,'DICE24_NULL'];receipt=q['null_receipt'];q['instrument']={'bodyStats':[{'body':i,'attempts':v} for i,v in enumerate(receipt['attempts'])]};null_check(packets[t,'DICE24'],q)
    if not q.get('FAIL'):
        own=measure(q);old=old_measure(q)
        for field in ('raw_hits','raw_opportunities','C5','J5','closures','noncommuting','triangle_agreements','triangle_failures'):assert own[field]==old[field],(t,field)
assert packets[646100047,'DICE24_NULL']['FAIL'] and not old_measure(packets[646100047,'DICE24'])['C5']
# independently reconstruct sharp completion numerators, no use of reducer in this assertion.
for arm in ('DICE24','K0'):
    group=[v for v in planted if v['arm']==arm];complete=[v for v in group if v['status']=='OK'];miss=[v for v in group if v['status']=='FAIL'];net=sum(int(v['original_C5'])-int(v['null_C5']) for v in complete);u=sum(v['original_C5'] for v in miss)
    assert r['contrasts'][arm+'/all']['bounds_numerators']==[net+u-len(miss),net+u]
save(P/'PREFLIGHT.json',{'status':'PASS','actual_runner_fixtures':['success','null_fail',*mutants,'budget','control','sensitivity'],'serialized_population':256,'exposed_originals_checked':checks,'historical_failure_receipt':True,'repair':'prior sensitivity plant lacked a missing-original combination; corrected once before this preflight','note':'shared canonical discovery/source/key, task-owned physical, graph, lag and ledger consumers; historical 646 calculations exposed only for controls'})
clock('preflight_complete')
