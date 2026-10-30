from study621 import *
from second599 import verify
import audit611 as A
from controls621 import row
from pilot621 import full_power,criticals
import copy

def main():
 clock('validation_before');checkseal('FREEZE.json')
 receipt=[];total=0;nulls=0
 for stage in ('physical','pilot'):
  src=G/stage/'packets.jsonl';dst=G/stage/'replay.jsonl';node('worker621.cjs',G/stage/'jobs.json',dst,START.timestamp()+CAP-RESERVE,timeout=clock(stage+'_deterministic_replay'))
  assert src.read_bytes()==dst.read_bytes();qs=T.rows(src);by={(p['id'],p['trial']):p for p in qs};chars=0
  for p in qs:
   if p['control']:T.S.null_verify(p,by[p['parent_id'],p['trial']]);nulls+=1
   else:chars+=verify(p)
  total+=chars;receipt.append(dict(stage=stage,packets=len(qs),independent_roundtrip_characters=chars,replay=pin(dst)))
  clock(stage+'_replay_checkpoint')
 qs=T.rows(G/'physical/packets.jsonl');scores=T.rows(G/'physical/scores.jsonl');by={(r['id'],r['trial']):r for r in scores};t=qs[0]['trial']
 names=['K0','LF4_TC6','QT_TC6_3','R_2_0','R_8_2','R_41_3','G_16','G_41'];sample=[q for q in qs if q['trial']==t and q['id'].removesuffix('_NULL') in names];assert len(sample)==16
 audits=[]
 for p in sample:
  h=A.slow_detect(p['S']);assert h==p['H'];r=A.slow_floors(p['S'],h);saved=by[p['id'],p['trial']]
  for k,v in r.items():assert saved[k]==v,(p['id'],k,saved[k],v)
  hits,opp=A.slow_lags(p['S']);assert hits==saved['lag_counts'] and opp==saved['opportunities']
  for b,(a,z) in zip(T.BINS,T.S.C.EDGES):assert saved['occupancy_'+b]==sum(hits[a:z])/sum(opp[a:z])
  audits.append(dict(id=p['id'],trial=p['trial'],passages=len(h),floor_hits=r['hits']));clock('slow_recount_'+str(len(audits)))
 # Rebuild the actual saved finalizer tables from their serialized rows into
 # empty output paths. No cohort floors are aggregated after the binding stop.
 rebuilt=G/'empty_rebuild';rebuilt.mkdir(exist_ok=False);nf=0
 for p in sorted((G/'finalizer').glob('*.summary.json')):
  expected=json.loads(p.read_text());rs=json.loads(p.with_name(p.name.replace('.summary.json','.json')).read_text());z=T.aggregate(rs,256);c=next(r['id'] for r in rs if r['id']!='K0' and not r['id'].endswith('_NULL'));branch=p.name[len(c)+1:-len('.summary.json')]
  v=finish(rs,z,c,branch if branch in ('FAILED_CONTROL','UNPOWERED','NO_ELIGIBLE_CELL') else None)
  obj=dict(summary=z,verdict=v,table=table(z));(rebuilt/p.name).write_text(json.dumps(obj,sort_keys=True));assert obj==expected;assert json.dumps(obj,sort_keys=True)==json.dumps(expected,sort_keys=True);nf+=1
 assert nf==279
 powers=[full_power(n) for n in (256,512)];assert powers==json.loads((D/'POWER.json').read_text())['sizes']
 # Independent finite n oracle checks exact McNemar cutoffs and the entire
 # conjunction against exhaustive Bernoulli triples, not just marginal tests.
 import itertools
 tiny=[]
 for n in range(1,6):
  cuts=criticals(n)
  for w in range(n+1):
   for l in range(n-w+1):
    exact=sum(math.comb(w+l,j) for j in range(w,w+l+1))/2**(w+l)
    assert bool(w>=cuts[w+l] and w>l)==(w>l and exact<=.05)
  tiny.append(n)
 save('REPLAY.json',dict(status='PASS',cohorts=receipt,originals_independent_reencryption_decode_characters=total,protected_null_constraints_checked=nulls,physical_scope='All68physical and544pilot originals independently encoded and decoded. All612nulls have independent histogram/opening/block/no-double receipt checks and deterministic transformation replay; nulls are randomized controls, not claimed to be ciphertexts under the parent cipher key.',slow_recount_blocks=len(audits),audits=audits,empty_finalizer_table_rebuilds=nf,canonical_json_equal=True,power_recomputed_equal=True,exact_mcnemar_cutoffs_independent_tiny_n=tiny,selection_and_confirmation='No packets: binding UNPOWERED stop. No research continuation.'))
 clock('validation_complete')
if __name__=='__main__':main()
