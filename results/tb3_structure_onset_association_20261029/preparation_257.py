"""Pre-freeze production fault tests and the fixed mechanical pilot."""
import copy,json,time,sys
from pathlib import Path
from precheck_257 import lines,G
import pipeline_257 as P
import physical_257 as A
import exact_tests_257 as X
O=Path(__file__).resolve().parent; T=O/'generated';T.mkdir(exist_ok=True)

def fixture(zero=False):
    rows=[]
    for i in range(256):
        en=i<128; j=i%128;on=not zero and j<(5 if en else 6)
        rows.append({'trial':i,'language':'en' if en else 'fi','book':i%9,'source_trial':i+1000,'key_trial':i+2000,'b':'120' if on else '100','C6':'33','S2':40,'early':8,'onset':on,'E8_only':True,'hits':{k:bool((i+u)%3) for u,k in enumerate(P.FIELDS)},'closure_status':'AT_LEAST','triangle_failures':0})
    return rows

def routes():
    rows=fixture();p=T/'route.jsonl';out=T/'route_result.json';P.export(rows,p)
    assert P.finalize(p,rows,out)=='PASS';good=json.loads(out.read_text())['result']
    assert good['E8_sensitivity']['pooled']['onset']==11 and sum(good['tables']['pooled']['passages']['onset_hit_miss'])==11
    failures={}
    for name in ('missing','duplicate','corrupt_hit','corrupt_scalar','wrong_stratum','wrong_onset','truncated'):
        bad=copy.deepcopy(rows)
        if name=='missing':bad.pop()
        elif name=='duplicate':bad[-1]=copy.deepcopy(bad[0])
        elif name=='corrupt_hit':bad[0]['hits']['passages']=not bad[0]['hits']['passages']
        elif name=='corrupt_scalar':bad[0]['b']='121'
        elif name=='wrong_stratum':bad[0]['language']='fi'
        elif name=='wrong_onset':bad[0]['onset']=False
        P.export(bad,p)
        if name=='truncated':
            data=p.read_bytes();p.write_bytes(data[:-10])
        failures[name]=P.finalize(p,rows,out);assert failures[name]=='DISCREPANCY'
    zero=fixture(True);P.export(zero,p);assert P.finalize(p,zero,out)=='PASS';z=json.loads(out.read_text())['result']
    assert all(x['p_reduced']['numerator']==x['p_reduced']['denominator'] and not x['reject_at_0.01'] for x in z['tests'].values())
    assert z['tables']['pooled']['passages']['risk_difference'] is None
    return failures

def physical():
    ids={x['trial'] for x in json.loads((O/'JOIN_AND_PRECHECK.json').read_text())['fixed_eight_exact_recounts']}
    packets=[q for q in lines(G/'main_v2_packets.jsonl') if q['id']=='TB3' and q['trial'] in ids]
    scores={s['trial']:s for s in lines(G/'main_v2_scores.jsonl') if s['id']=='TB3' and s['trial'] in ids}
    assert len(packets)==len(scores)==8;elapsed=[]
    for q in packets:
        t=time.monotonic();s=scores[q['trial']];P.make_row(q,s);h=A.detect(q['S']);assert h==q['H'];z=A.audit_structure(q['S'],h)
        assert all(s[k]==v for k,v in z.items());assert A.codec(q)==1027
        elapsed.append({'trial':q['trial'],'seconds':time.monotonic()-t})
    return elapsed

def main():
    X.selftest();t=time.monotonic();fault=routes();route=time.monotonic()-t;t=time.monotonic();mechanical=physical();duration=time.monotonic()-t
    forecast=duration*3+route*3+300 # Includes 19 structure audits, full recount/export, controls and conservative allowance.
    assert forecast<7200
    result={'status':'PASS','mechanical':mechanical,'mechanical_seconds':duration,'route_seconds':route,'forecast_seconds':forecast,'forecast_basis':'three times eight-packet audit plus three route runs and 300 seconds allowance; permits 24 physical audits and 256 exact scalar recounts','production_fault_cases':fault,'zero_onset_no_significance':'PASS'}
    (O/'PREPARATION_257.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
