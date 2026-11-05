"""Independent owner-grade check, preserving incomplete class counts."""
from sp1083_common import *
from sp1083_recount import literal,legal

def main():
 clock('stage4_owner_rule_recount_before');rows=0;partial=0
 for p in sorted(R.glob('*_OWNER_GRADE1083.json')):
  tag=p.name.removesuffix('_OWNER_GRADE1083.json');g=read(p);data=read(R/f'{tag}_INPUT_SEAL1083.json');outs=read(R/f'{tag}_OUTPUT_SEAL1083.json')['calls'];A={'A27':27,'FI29':29,'EN32':32}[data['kind']];successes=0
  for case,row in zip(data['cases'],g['rows']):
   call=next(v for v in outs if v['i']==case['i']and v['kind']=='plant');assert sha(ROOT/call['selection']['path'])==call['selection']['sha256'];sel=read(ROOT/call['selection']['path'])['selected'];ans=read(ROOT/case['answer']['path']);truth=ans['plaintext'];ct=read(ROOT/case['plant']['path'])['ciphertext'];legal(ans['witness'],data['arm'],A=A);assert literal(ans['witness'],truth)==ct;ok=False;correct=0;res=[]
   if sel is not None:
    legal(sel,data['arm'],A=A);assert all(0<=a<A for r in sel['text']for a in r);assert literal(sel,sel['text'])==ct;correct=sum(x==y for r,s in zip(truth,sel['text'])for x,y in zip(r,s));res=[dict(body=i,offset=j,truth=x,selected=y)for i,(r,s)in enumerate(zip(truth,sel['text']))for j,(x,y)in enumerate(zip(r,s))if x!=y];ok=correct>=1007;assert (correct==1027)==(not res)
   assert row['success']==ok and row['correct']==correct;assert row['residuals_certified']==(sel is not None);assert row['residuals']==res;successes+=ok;partial+=int(ok and row['status']!='COMPLETE');rows+=1
   if row['status']!='COMPLETE':assert row['complete_classes']is None and row['true_class_rank']is None
  nulls=[read(ROOT[v['call']['output']['path']])for v in outs if v['kind']!='plant'];silent=all(v['status']=='COMPLETE'and not v['witnesses']for v in nulls);assert g['successes']==successes and g['passed']==(successes>=3 and silent)
 # Each newly enabled target access must cite a newly frozen fresh gate,
 # never only a posthoc owner evaluation of the original cohorts.
 extra=[]
 for fp in R.glob('*_OWNER_GATE_FREEZE1083.json'):
  t=fp.name.removesuffix('_OWNER_GATE_FREEZE1083.json');ep=R/f'{t}_EYE_FREEZE1083.json'
  if ep.exists():
   e=read(ep);assert e['gate']['path']==str((R/f'{t}_gate_owner_OWNER_GRADE1083.json').relative_to(ROOT));assert read(ROOT/e['gate']['path'])['passed'];extra.append(dict(arm=t,gate=e['gate'],fresh_gate_freeze=pin(fp)))
 write(R/'OWNER_RECOUNT1083.json',dict(rows=rows,certified_recoveries_from_incomplete_censuses=partial,additional_eye_gates=extra,mismatches=0,proof='Exact equality suffices for a unique plaintext; otherwise two independently legal keys with different plaintexts and identical full ciphertext constructively prove nonuniqueness and equivalence. Counts/ranks remainUNKNOWN on capped enumeration.'));clock('stage4_owner_rule_recount_complete',rows=rows,partial_certified=partial);checkpoint('independently verify literal owner grades and fresh extra Eye gates')
if __name__=='__main__':main()
