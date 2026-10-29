import hashlib,json
from step191 import GEN,OUT,lines,save,score,now
from step191_analysis import recount,summarize,control
now('analysis_rehearsal_before')
ps=lines(GEN/'rehearsal_new_packets.jsonl');rs=[score(p) for p in ps]
assert all(recount(p,s) for p,s in zip(ps[:16],rs[:16])); summary=summarize(rs[::2],rs[1::2],ps[1::2]);assert summary['paired_bootstrap95']
p=ps[1];new=json.loads(json.dumps(p));f=lambda x:(x*2+1)%83
new['S']=[[f(x) for x in s] for s in p['S']]
for h in new['H']:h['arrows']=[[f(x),f(y)] for x,y in h['arrows']]
a,b=score(p),score(new)
for k in ['b','flatness','bc','T_b','T_bc','EW_b','S2','C6','E8','P8','passages','extras','closures','noncommuting','triangle_agreements']:assert abs(a[k]-b[k])<1e-9,k
c=control(ps[0]);assert c['status'] in ['FEASIBLE','NO_CHANGE_FOUND']
payload={'recount_packets':16,'bootstrap_resamples':9999,'global_permutation_invariance':True,'control_fixture':c,'finalizer_json_roundtrip':True,'summary':summary}
tmp=GEN/'finalizer_fixture.json';tmp.write_text(json.dumps(payload,allow_nan=False));assert json.loads(tmp.read_text())==payload
save('ANALYSIS_REHEARSAL.json',{'pass':True,'recount_packets':16,'bootstrap_resamples':9999,'global_permutation_invariance':True,'control_fixture':c,'finalizer_json_roundtrip':True,'fixture_sha256':hashlib.sha256(tmp.read_bytes()).hexdigest()});now('analysis_rehearsal_after')
