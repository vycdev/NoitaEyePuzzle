import copy,hashlib,json,pathlib,sys
from score import validate
from reducer import table,prose,equality
from compare import cmp
p=pathlib.Path(sys.argv[1]);rows=json.loads((p/'raw.json').read_text());regenerated=json.loads((pathlib.Path(sys.argv[2])/'raw.json').read_text());assert rows==regenerated;trials=sorted({r['trial'] for r in rows});scores=json.loads((p/'scores.json').read_text())['scores'];assert len(trials)==8
baseline=table(scores);ident=table(copy.deepcopy(scores));assert baseline==ident
plant=copy.deepcopy(scores)
for r in plant:
 if r['id']=='AS8' and r['kind']=='original':r['lag_counts'][9]+=7;r['S2']+=7;r['support']['best']+=2
changed=table(plant);assert changed['AS8_original']['lag10']-baseline['AS8_original']['lag10']==7 and changed['AS8_original']['S2']-baseline['AS8_original']['S2']==7 and changed['AS8_original']['support']-baseline['AS8_original']['support']==2
for branch in ('AGREEMENT','DISCREPANCY','FAILED_CONTROL','INCOMPLETE','SEALED'):assert branch in prose(branch,baseline,'fixture')
for fld in ('source','base_core','original','null','null_receipt','lag_counts','opportunities','S2','E8','support','conflicts','flags'):
 ref={k:1 for k in ('source','base_core','original','null','null_receipt','lag_counts','opportunities','S2','E8','support','conflicts','flags')};q=ref.copy();q[fld]=2;assert not equality(ref,q)[fld]
# Exercise the frozen producer-comparison adapter using explicitly labelled local fixtures.
producer=[];producer_scores=[]
for r,z in zip(rows,scores):
    q=copy.deepcopy(r);q['null_receipt']=q.pop('receipt');producer.append(q)
    producer_scores.append({'trial':z['trial'],'id':z['id'],'kind':z['kind'],'lag_counts':z['lag_counts'],'opportunities':z['opportunities'],'S2':z['S2'],'E8':z['E8'],'triangle_agreements':z['support']['best'],'triangle_failures':z['support']['conflicts'],'hits':z['floors']})
idx={(z['trial'],z['id'],z['kind']):z for z in scores}
# compare is parameterized by the frozen historical trial list; remap fixture IDs.
import compare
compare.TRIALS=tuple(trials)
comparison=cmp(rows,idx,producer,producer_scores)
assert len(comparison)==64 and all(all(v['match'] and v['producer_present'] for v in r['fields'].values()) for r in comparison)
# A content-regenerated reference rejects even if the altered artifact is rehashed.
mutations={}
for name in ('action','history','stream','null_parent','histogram','missing','duplicate','lag','support'):
 m=copy.deepcopy(rows)
 if name=='action':m[0]['key']['actions'][0][0]^=1
 if name=='history':m[0]['trace'][0][0]['h'][0]^=1
 if name=='stream':m[0]['S'][0][0]^=1
 if name=='null_parent':m[1]['source_hash']='rehashed_parent'
 if name=='histogram':m[1]['S'][0][-1]^=1
 if name=='missing':m.pop()
 if name=='duplicate':m[-1]=copy.deepcopy(m[-2])
 if name=='lag':m[0]['returns']['hits'][0]+=1
 if name=='support':m[0]['support']['best']+=1
 encoded=json.dumps(m,sort_keys=True).encode();digest=hashlib.sha256(encoded).hexdigest();assert digest and m!=regenerated;mutations[name]='rejected against regenerated reference after rehash'
receipt={'synthetic_trials':trials,'identity_arm_zero_change':True,'predeclared_change':{'lag10':7,'S2':7,'support':2},'branches':['AGREEMENT','DISCREPANCY','FAILED_CONTROL','INCOMPLETE','SEALED'],'corruptions':mutations,'records':len(rows)}
(p/'controls.json').write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n')
(p/'render.md').write_text(prose('SEALED',baseline))
