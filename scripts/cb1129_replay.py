"""Deduplicated sealed-synthetic replay under the cap-aware1129 contract."""
from cb1129_runner import *
from cb1129_diagnose import parse1122

def historical_calls():
 # Completion is a full replacement seal, not a supplement to concatenate.
 pilot=sealed1122('COMPLETION_OUTPUT_SEAL1122.json')['rows'];gate=sealed1122('GATE_OUTPUT_SEAL1122.json')['rows']
 selected=[r for r in pilot if r['rung']==151 or r['result']['status'] in ['COMPLETE','EMPTY']]+gate
 bylabel=collections.OrderedDict()
 for r in selected:
  label=r['result']['label']
  if label in bylabel:assert bylabel[label]==r
  else:bylabel[label]=r
 assert len(bylabel)==2005 and collections.Counter(r['rung'] for r in bylabel.values())=={151:992,52:663,18:350}
 return list(bylabel.values())

def contract():
 (R/'REPLAY_CONTRACT1129.md').write_text('''# REPLAY_CONTRACT1129 — before replay

Compare canonical verdict and complete key set (including exact unused-entry multiplicities), with timing excluded, for exactly 2,005 distinct completed1122 synthetic calls:992 at151,663 at52,350 at18. The completion seal already includes the initial pilot; use it alone. Assert distinct labels and counts before materializing. No state carries between cribs.

Both engines complete: a verdict or canonical key-set disagreement is FAILED_CONTROL and stops at that call. One side capped: rerun that call alone with 10x caps (600s true,100s wrong/null,100million nodes); if complete, it must agree. Still capped is SPEED_GAP, never an alternate key or exclusion. All992 at151 must complete and agree; any151SPEED_GAP is REPLAY_SLOW1129 and stops before any Eye access. Short-rung SPEED_GAPs are disclosed and do not stop. A partial capped key set never counts as the complete set. No timing comparison itself is a soundness verdict.

The batch may materialize later results before comparison; if a completed disagreement occurs, stop new search immediately and audit only existing outputs. Every reported key is independently replayed at closeout. The same one-capped rerun rule applies to the frozen1122Eye replay only after fresh-gate pass and pushedFREEZE1129.
''')

def replay():
 clock('stage1_replay_before');contract();refs=historical_calls();members={r['uid']:r['model'] for r in read(R/'MEMBERS1129.json')};groups=collections.OrderedDict();meta={}
 for i,ref in enumerate(refs):
  ct,crib=parse1122(ref);label=f'replay{i}';m=members[ref['uid']];key=(ref['uid'],tuple(map(tuple,ct)))
  groups.setdefault(key,(m,ct,[]))[2].append(dict(label=label,crib=crib,seconds=60 if ref['kind']=='true' else 10));meta[label]=(ref,m,ct,crib)
 write(R/'REPLAY_INPUT1129.json',dict(calls=2005,unique_labels=True,by_rung={151:992,52:663,18:350},contract=pin(R/'REPLAY_CONTRACT1129.md'),materialized_once=True))
 rows,rec=run_blocks(list(groups.values()),'replay1122_synthetic');matched=collections.Counter();reruns=[];gaps=[];fails=[]
 for r in rows:
  ref,m,ct,crib=meta[r['label']];old=read(ROOT/ref['result']['output']['path']);assert sha(ROOT/ref['result']['output']['path'])==ref['result']['output']['sha256']
  if r['status']=='CAPPED':
   rr,re=run_blocks([(m,ct,[dict(label=r['label']+'_10x',crib=crib,seconds=600 if ref['kind']=='true' else 100,cap=100000000)])],r['label']+'_10x')
   reruns.append(dict(label=ref['result']['label'],rung=ref['rung'],initial=r,result=rr[0],receipt=re));r=rr[0]
  if r['status']=='CAPPED':gaps.append(dict(label=ref['result']['label'],rung=ref['rung'],result=r));continue
  same=r['status']==old['status'] and r['complete_key_count']==ref['result']['complete_key_count'] and canonical(m,ct,r['keys'])==canonical(m,ct,old['keys'])
  if not same:
   fails.append(dict(ref=ref,result=r,historical=old));write(R/'FAILED_CONTROL1129.json',dict(status='FAILED_CONTROL',first=fails[0]));break
  matched[ref['rung']]+=1
 status='FAILED_CONTROL' if fails else 'REPLAY_SLOW1129' if any(g['rung']==151 for g in gaps) else 'PASS'
 write(R/'REPLAY1129.json',dict(status=status,calls_materialized=len(rows),distinct_calls=2005,duplicate_calls=0,matches=sum(matched.values()),matched_by_rung=dict(matched),speed_gaps=gaps,failures=fails,reruns=reruns,receipt=rec,timing_excluded=True,keys_compared_canonically=True))
 clock('stage1_replay_complete',status=status,matches=sum(matched.values()),gaps=len(gaps),failures=len(fails));checkpoint('stage1 corrected distinct replay and cap-aware agreement')
 if status!='PASS':raise RuntimeError(status)
if __name__=='__main__':replay()
